package com.nexus.control

import android.app.*
import android.content.Context
import android.content.Intent
import android.os.BatteryManager
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import kotlinx.coroutines.*
import org.json.JSONObject

class NexusService : Service() {
    private lateinit var wsManager: WebSocketManager
    private val serviceScope = CoroutineScope(Dispatchers.IO + SupervisorJob())
    private var isRunning = false

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val serverUrl = intent?.getStringExtra("SERVER_URL") ?: return START_NOT_STICKY
        val token = intent?.getStringExtra("DEVICE_TOKEN") ?: return START_NOT_STICKY

        startForeground(1, buildNotification("NEXUS Aktif", "Menghubungkan ke server..."))
        
        wsManager = WebSocketManager(serverUrl, token)
        wsManager.connect()
        isRunning = true

        startTelemetryLoop()
        return START_STICKY
    }

    private fun startTelemetryLoop() {
        serviceScope.launch {
            while (isRunning) {
                try {
                    val batteryIntent = registerReceiver(null, android.content.IntentFilter(Intent.ACTION_BATTERY_CHANGED))
                    val level = batteryIntent?.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) ?: -1
                    val scale = batteryIntent?.getIntExtra(BatteryManager.EXTRA_SCALE, -1) ?: -1
                    val batteryPct = if (scale > 0) (level * 100 / scale.toFloat()).toInt() else 0

                    val telemetryJson = JSONObject().apply {
                        put("type", "telemetry")
                        put("battery_level", batteryPct)
                        put("network_type", "Active")
                        put("uptime_seconds", android.os.SystemClock.elapsedRealtime() / 1000)
                    }
                    
                    wsManager.sendMessage(telemetryJson.toString())
                    updateNotification("NEXUS Aktif", "Terhubung. Baterai: $batteryPct%")
                    
                } catch (e: Exception) {
                    e.printStackTrace()
                }
                delay(30000) // 30 detik
            }
        }
    }

    override fun onDestroy() {
        isRunning = false
        wsManager.disconnect()
        serviceScope.cancel()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun buildNotification(title: String, content: String): Notification {
        return NotificationCompat.Builder(this, "NEXUS_CHANNEL")
            .setContentTitle(title)
            .setContentText(content)
            .setSmallIcon(android.R.drawable.stat_sys_download_done)
            .setOngoing(true)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }

    private fun updateNotification(title: String, content: String) {
        val notificationManager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        notificationManager.notify(1, buildNotification(title, content))
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel("NEXUS_CHANNEL", "NEXUS Connection", NotificationManager.IMPORTANCE_LOW)
            val manager = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            manager.createNotificationChannel(channel)
        }
    }
}
