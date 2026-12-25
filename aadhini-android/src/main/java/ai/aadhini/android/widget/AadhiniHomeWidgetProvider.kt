package ai.aadhini.android.widget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.provider.AlarmClock
import android.provider.CalendarContract
import android.net.Uri
import android.widget.RemoteViews
import ai.aadhini.android.R
import ai.aadhini.android.widget.demo.WidgetDemoActivity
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

            // Weather stays honest until a live weather source is connected.
            views.setTextViewText(R.id.widget_weather_temp, "--°")
            views.setTextViewText(R.id.widget_weather_place, "Weather")

            val pulseItems = listOf(
                "Aadhini is ready",
                "No urgent alerts",
                "Your day at a glance",
                "All systems quiet"
            )
            val slot = ((System.currentTimeMillis() / 60_000L) % pulseItems.size).toInt()
            views.setTextViewText(R.id.widget_live_pulse, pulseItems[slot])

            // Native Android destinations: Clock/Alarms, Calendar, and Weather.
            val clockIntent = Intent(AlarmClock.ACTION_SHOW_ALARMS)
            val calendarUri = CalendarContract.CONTENT_URI.buildUpon()
                .appendPath("time")
                .appendPath(now.time.toString())
                .build()
            val calendarIntent = Intent(Intent.ACTION_VIEW).setData(calendarUri)
            val weatherIntent = Intent("android.intent.action.MAIN")
                .addCategory("android.intent.category.APP_WEATHER")
            if (weatherIntent.resolveActivity(context.packageManager) == null) {
                weatherIntent.action = Intent.ACTION_VIEW
                weatherIntent.data = Uri.parse("https://www.google.com/search?q=weather+near+me")
                weatherIntent.categories?.clear()
            }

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
        }

        private fun activityIntent(context: Context, intent: Intent, requestCode: Int): PendingIntent {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            return PendingIntent.getActivity(
                context,
                requestCode,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        private fun demoIntent(context: Context, destination: String, requestCode: Int): PendingIntent {
            val intent = Intent(context, WidgetDemoActivity::class.java)
                .putExtra(WidgetDemoActivity.EXTRA_DESTINATION, destination)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            return PendingIntent.getActivity(
                context,
                requestCode,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }
    }
}
