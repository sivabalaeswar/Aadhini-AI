package ai.aadhini.core.engine

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import ai.aadhini.core.memory.Memory
import ai.aadhini.core.memory.MemoryId
import ai.aadhini.core.memory.MemoryType
import org.json.JSONObject
import java.util.UUID

/**
 * Durable Android-backed implementation of [MemoryEngine].
 *
 * The existing [BasicMemoryEngine] remains available as the lightweight in-memory
 * implementation. This class stores records in the app-private SQLite database.
 * It never clears data on construction or upgrade.
 */
class SqliteMemoryEngine(
    context: Context,
    databaseName: String = DEFAULT_DATABASE_NAME
) : MemoryEngine, AutoCloseable {

    private val helper = MemoryDatabaseHelper(context.applicationContext, databaseName)

    @Synchronized
    override fun remember(content: String): Memory {
        val memory = Memory(
            id = MemoryId("memory-${UUID.randomUUID()}"),
            type = MemoryType.SHORT_TERM,
            content = content,
            properties = mapOf("source" to "aadhini-core")
        )
        val values = ContentValues().apply {
            put(COLUMN_ID, memory.id.value)
            put(COLUMN_TYPE, memory.type.name)
            put(COLUMN_CONTENT, memory.content)
            put(COLUMN_PROPERTIES, encodeProperties(memory.properties))
            put(COLUMN_CREATED_AT, System.currentTimeMillis())
        }
        helper.writableDatabase.insertOrThrow(TABLE_MEMORIES, null, values)
        return memory
    }

    @Synchronized
    override fun recall(): List<Memory> {
        val memories = mutableListOf<Memory>()
        helper.readableDatabase.query(
            TABLE_MEMORIES,
            arrayOf(COLUMN_ID, COLUMN_TYPE, COLUMN_CONTENT, COLUMN_PROPERTIES),
            null,
            null,
            null,
            null,
            "$COLUMN_CREATED_AT ASC, rowid ASC"
        ).use { cursor ->
            while (cursor.moveToNext()) {
                val typeName = cursor.getString(1)
                val type = runCatching { MemoryType.valueOf(typeName) }
                    .getOrDefault(MemoryType.UNKNOWN)
                memories += Memory(
                    id = MemoryId(cursor.getString(0)),
                    type = type,
                    content = cursor.getString(2),
                    properties = decodeProperties(cursor.getString(3))
                )
            }
        }
        return memories
    }

    @Synchronized
    override fun clear() {
        helper.writableDatabase.delete(TABLE_MEMORIES, null, null)
    }

    override fun close() {
        helper.close()
    }

    private fun encodeProperties(properties: Map<String, Any>): String {
        val json = JSONObject()
        properties.forEach { (key, value) ->
            when (value) {
                is String, is Boolean, is Int, is Long, is Double, is Float -> json.put(key, value)
                else -> json.put(key, value.toString())
            }
        }
        return json.toString()
    }

    private fun decodeProperties(raw: String): Map<String, Any> {
        val json = runCatching { JSONObject(raw) }.getOrElse { return emptyMap() }
        return buildMap {
            val keys = json.keys()
            while (keys.hasNext()) {
                val key = keys.next()
                val value = json.opt(key)
                if (value != null && value !== JSONObject.NULL) put(key, value)
            }
        }
    }

    private class MemoryDatabaseHelper(
        context: Context,
        name: String
    ) : SQLiteOpenHelper(context, name, null, DATABASE_VERSION) {
        override fun onCreate(db: SQLiteDatabase) {
            db.execSQL(
                """
                CREATE TABLE $TABLE_MEMORIES (
                    $COLUMN_ID TEXT PRIMARY KEY NOT NULL,
                    $COLUMN_TYPE TEXT NOT NULL,
                    $COLUMN_CONTENT TEXT NOT NULL,
                    $COLUMN_PROPERTIES TEXT NOT NULL,
                    $COLUMN_CREATED_AT INTEGER NOT NULL
                )
                """.trimIndent()
            )
            db.execSQL(
                "CREATE INDEX idx_aadhini_memory_created ON $TABLE_MEMORIES($COLUMN_CREATED_AT)"
            )
        }

        override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
            // Deliberately preserve existing data. Add future schema migrations here.
        }
    }

    companion object {
        const val DEFAULT_DATABASE_NAME = "aadhini_memory.db"
        private const val DATABASE_VERSION = 1
        private const val TABLE_MEMORIES = "memories"
        private const val COLUMN_ID = "id"
        private const val COLUMN_TYPE = "type"
        private const val COLUMN_CONTENT = "content"
        private const val COLUMN_PROPERTIES = "properties_json"
        private const val COLUMN_CREATED_AT = "created_at"
    }
}
