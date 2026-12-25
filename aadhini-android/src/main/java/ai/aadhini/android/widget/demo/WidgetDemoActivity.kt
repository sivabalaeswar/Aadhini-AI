package ai.aadhini.android.widget.demo

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.graphics.Typeface
import android.view.Gravity
import android.widget.LinearLayout
import android.widget.TextView

class WidgetDemoActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val destination = intent.getStringExtra(EXTRA_DESTINATION) ?: "home"
        val title = when (destination) {
            "aadhini" -> "A"
            "nira" -> "N"
            "search" -> "Search"
            "pulse" -> "Live Pulse"
            else -> "Aadhini"
        }
        val description = when (destination) {
            "aadhini" -> "Aadhini OS demo destination"
            "nira" -> "NiRa conversation demo destination"
            "search" -> "Universal Search demo destination"
            "pulse" -> "Unified Brief demo destination"
            else -> "Widget demo"
        }

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(32, 32, 32, 32)
            setBackgroundColor(Color.rgb(7, 13, 31))
        }
        val heading = TextView(this).apply {
            text = title
            textSize = 42f
            setTypeface(typeface, Typeface.BOLD)
            setTextColor(Color.rgb(115, 220, 255))
            gravity = Gravity.CENTER
        }
        val body = TextView(this).apply {
            text = description + "\n\nTemporary destination. The real Aadhini / NiRa screen will be linked after those screens are finalized."
            textSize = 16f
            setTextColor(Color.rgb(220, 230, 245))
            gravity = Gravity.CENTER
            setPadding(16, 24, 16, 24)
        }
        val close = TextView(this).apply {
            text = "CLOSE"
            textSize = 14f
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
            setPadding(28, 16, 28, 16)
            setBackgroundColor(Color.rgb(47, 65, 110))
            setOnClickListener { finish() }
        }
        root.addView(heading)
        root.addView(body)
        root.addView(close)
        setContentView(root)
    }

    companion object {
        const val EXTRA_DESTINATION = "ai.aadhini.android.widget.DESTINATION"
    }
}
