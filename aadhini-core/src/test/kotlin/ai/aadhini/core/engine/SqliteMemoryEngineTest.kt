package ai.aadhini.core.engine

import android.content.Context
import ai.aadhini.core.memory.MemoryType
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment

@RunWith(RobolectricTestRunner::class)
class SqliteMemoryEngineTest {

    private lateinit var context: Context
    private val databaseName = "memory-test-${System.nanoTime()}.db"

    @Before
    fun setUp() {
        context = RuntimeEnvironment.getApplication()
        context.deleteDatabase(databaseName)
    }

    @After
    fun tearDown() {
        context.deleteDatabase(databaseName)
    }

    @Test
    fun rememberPersistsAcrossEngineRecreation() {
        val firstEngine = SqliteMemoryEngine(context, databaseName)
        val saved = firstEngine.remember("Aadhini persistent memory test")
        firstEngine.close()

        val reopenedEngine = SqliteMemoryEngine(context, databaseName)
        try {
            val recalled = reopenedEngine.recall()
            assertEquals(1, recalled.size)
            assertEquals(saved.id, recalled.single().id)
            assertEquals(saved.content, recalled.single().content)
            assertEquals(MemoryType.SHORT_TERM, recalled.single().type)
        } finally {
            reopenedEngine.close()
        }
    }

    @Test
    fun rememberCreatesUniqueIdsForRapidWrites() {
        val engine = SqliteMemoryEngine(context, databaseName)
        try {
            val first = engine.remember("first")
            val second = engine.remember("second")

            assertNotEquals(first.id, second.id)
            assertEquals(2, engine.recall().size)
        } finally {
            engine.close()
        }
    }

    @Test
    fun clearRemovesRecordsOnlyWhenExplicitlyCalled() {
        val engine = SqliteMemoryEngine(context, databaseName)
        try {
            engine.remember("keep until explicit clear")
            assertEquals(1, engine.recall().size)

            engine.clear()

            assertTrue(engine.recall().isEmpty())
        } finally {
            engine.close()
        }
    }

    @Test
    fun propertiesSurviveSerializationRoundTrip() {
        val engine = SqliteMemoryEngine(context, databaseName)
        try {
            val saved = engine.remember("property round trip")
            val recalled = engine.recall().single()

            assertEquals(saved.properties["source"], recalled.properties["source"])
        } finally {
            engine.close()
        }
    }
}
