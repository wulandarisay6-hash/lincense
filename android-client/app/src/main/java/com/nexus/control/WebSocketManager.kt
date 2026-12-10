package com.nexus.control

import android.util.Log
import okhttp3.*
import java.util.concurrent.TimeUnit
import org.json.JSONObject

class WebSocketManager(private val serverUrl: String, private val deviceToken: String, val onCommandReceived: (JSONObject) -> Unit) {
    private var webSocket: WebSocket? = null
    private val client = OkHttpClient.Builder()
        .pingInterval(30, TimeUnit.SECONDS) 
        .build()
    
    private var reconnectAttempts = 0
    private var isManuallyClosed = false

    fun connect() {
        isManuallyClosed = false
        val request = Request.Builder()
            .url("$serverUrl/ws/device?token=$deviceToken")
            .build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                Log.d("NexusWS", "Terhubung ke server NEXUS via WSS/WS!")
                reconnectAttempts = 0
                sendMessage("""{"type": "handshake", "status": "connected"}""")
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                Log.d("NexusWS", "Pesan diterima: $text")
                try {
                    val json = JSONObject(text)
                    if (json.optString("type") == "command") {
                        onCommandReceived(json)
                    }
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }

            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                Log.e("NexusWS", "Koneksi gagal: ${t.message}")
                if (!isManuallyClosed) scheduleReconnect()
            }

            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                Log.d("NexusWS", "Koneksi ditutup: $reason")
                if (!isManuallyClosed) scheduleReconnect()
            }
        })
    }

    private fun scheduleReconnect() {
        reconnectAttempts++
        val delay = minOf(60000L, (1000L * Math.pow(2.0, reconnectAttempts.toDouble())).toLong())
        Log.d("NexusWS", "Mencoba koneksi ulang dalam $delay ms...")
        
        Thread {
            Thread.sleep(delay)
            if (!isManuallyClosed) connect()
        }.start()
    }

    fun sendMessage(jsonMessage: String) {
        webSocket?.send(jsonMessage)
    }

    fun disconnect() {
        isManuallyClosed = true
        webSocket?.close(1000, "Manual disconnect")
        webSocket = null
    }
}
