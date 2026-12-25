package ai.aadhini.android.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.AlarmClock
import android.provider.CalendarContract
import android.widget.RemoteViews
import ai.aadhini.android.R
import ai.aadhini.android.widget.demo.WidgetDemoActivity
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class AadhiniHomeWidgetProvider : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) {
        ids.forEach { updateWidget(context, manager, it) }
    }

    override fun onEnabled(context: Context) {
        val manager = AppWidgetManager.getInstance(context)
        val ids = manager.getAppWidgetIds(ComponentName(context, AadhiniHomeWidgetProvider::class.java))
        onUpdate(context, manager, ids)
    }

    companion object {
        private const val WEATHER_URL =
            "https://api.open-meteo.com/v1/forecast?latitude=11.515&longitude=79.33&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&timezone=Asia%2FKolkata"

        fun updateAll(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, AadhiniHomeWidgetProvider::class.java))
            ids.forEach { updateWidget(context, manager, it) }
        }

        private fun updateWidget(context: Context, manager: AppWidgetManager, widgetId: Int) {
            val views = RemoteViews(context.packageName, R.layout.widget_aadhini_home)
            val now = Date()
            views.setTextViewText(R.id.widget_time, SimpleDateFormat("hh:mm", Locale.getDefault()).format(now))
            views.setTextViewText(R.id.widget_ampm, SimpleDateFormat("a", Locale.getDefault()).format(now))
            views.setTextViewText(R.id.widget_date, SimpleDateFormat("EEE, d MMM", Locale.getDefault()).format(now))
            views.setTextViewText(R.id.widget_weather_temp, "--°")
            views.setTextViewText(R.id.widget_weather_place, "Virudhachalam")

            val pulseItems = listOf("Aadhini is ready", "No urgent alerts", "Your day at a glance", "All systems quiet")
            val slot = ((System.currentTimeMillis() / 60_000L) % pulseItems.size).toInt()
            views.setTextViewText(R.id.widget_live_pulse, pulseItems[slot])

            val clockIntent = Intent(AlarmClock.ACTION_SHOW_ALARMS)
            val calendarUri = CalendarContract.CONTENT_URI.buildUpon()
                .appendPath("time").appendPath(now.time.toString()).build()
            val calendarIntent = Intent(Intent.ACTION_VIEW).setData(calendarUri)
            val weatherIntent = Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com/search?q=weather+Virudhachalam"))

            views.setOnClickPendingIntent(R.id.widget_time, activityIntent(context, clockIntent, 10 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_ampm, activityIntent(context, clockIntent, 20 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_date, activityIntent(context, calendarIntent, 30 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_weather_temp, activityIntent(context, weatherIntent, 40 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_weather_place, activityIntent(context, weatherIntent, 50 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_live_pulse_container, demoIntent(context, "pulse", 100 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_search, demoIntent(context, "search", 200 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_a_button, demoIntent(context, "aadhini", 300 + widgetId))
            views.setOnClickPendingIntent(R.id.widget_n_button, demoIntent(context, "nira", 400 + widgetId))
            manager.updateAppWidget(widgetId, views)

            Thread {
                val weather = fetchWeather()
                val latest = RemoteViews(context.packageName, R.layout.widget_aadhini_home)
                latest.setTextViewText(R.id.widget_weather_temp, weather?.first ?: "--°")
                latest.setTextViewText(R.id.widget_weather_place, weather?.second ?: "Virudhachalam")
                AppWidgetManager.getInstance(context).updateAppWidget(widgetId, latest)
            }.start()
        }

        private fun fetchWeather(): Pair<String, String>? {
            var connection: HttpURLConnection? = null
            return try {
                connection = (URL(WEATHER_URL).openConnection() as HttpURLConnection).apply {
                    requestMethod = "GET"
                    connectTimeout = 8000
                    readTimeout = 8000
                }
                if (connection.responseCode != HttpURLConnection.HTTP_OK) return null
                val body = connection.inputStream.bufferedReader().use { it.readText() }
                val current = JSONObject(body).getJSONObject("current")
                val temperature = current.getDouble("temperature_2m").toInt().toString() + "°"
                Pair(temperature, weatherDescription(current.getInt("weather_code")) + " • VRI")
            } catch (_: Exception) {
                null
            } finally {
                connection?.disconnect()
            }
        }

        private fun weatherDescription(code: Int): String = when (code) {
            0 -> "Clear"
            1, 2 -> "Partly cloudy"
            3 -> "Cloudy"
            45, 48 -> "Fog"
            51, 53, 55, 56, 57 -> "Drizzle"
            61, 63, 65, 66, 67 -> "Rain"
            71, 73, 75, 77, 85, 86 -> "Snow"
            80, 81, 82 -> "Showers"
            95, 96, 99 -> "Thunderstorm"
            else -> "Weather"
        }

        private fun activityIntent(context: Context, intent: Intent, requestCode: Int): PendingIntent {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            return PendingIntent.getActivity(context, requestCode, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        }

        private fun demoIntent(context: Context, destination: String, requestCode: Int): PendingIntent {
            val intent = Intent(context, WidgetDemoActivity::class.java)
                .putExtra(WidgetDemoActivity.EXTRA_DESTINATION, destination)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            return PendingIntent.getActivity(context, requestCode, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        }
    }
}
