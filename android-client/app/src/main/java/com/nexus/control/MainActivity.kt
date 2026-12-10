package com.nexus.control

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import kotlinx.coroutines.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class MainActivity : AppCompatActivity() {

    // ========================================================
    // GANTI URL INI UNTUK TARGET JARAK JAUH (REMOTE)
    // Contoh HTTPS: "https://domain-kamu.bot-hosting.net"
    // Contoh Lokal : "http://192.168.1.100:8000"
    // ========================================================
    private val baseUrl = "https://domain-kamu.bot-hosting.net" 
    
    private val client = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .build()
    private val scope = CoroutineScope(Dispatchers.Main + SupervisorJob())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val etCode = findViewById<EditText>(R.id.etCode)
        val etName = findViewById<EditText>(R.id.etName)
        val btnPair = findViewById<Button>(R.id.btnPair)

        if (android.os.Build.VERSION.SDK_INT >= 33) {
            ActivityCompat.requestPermissions(this, arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 101)
        }

        btnPair.setOnClickListener {
            val code = etCode.text.toString().trim()
            val name = etName.text.toString().trim()
            
            if (code.isNotEmpty() && name.isNotEmpty()) {
                btnPair.isEnabled = false
                btnPair.text = "Menghubungkan..."
                pairDevice(code, name, btnPair)
            } else {
                Toast.makeText(this, "Isi kode dan nama perangkat!", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun pairDevice(code: String, name: String, btn: Button) {
        scope.launch {
            try {
                val json = JSONObject().apply {
                    put("pairing_code", code)
                    put("name", name)
                    put("model", android.os.Build.MODEL)
                    put("android_version", android.os.Build.VERSION.RELEASE)
                }
                
                val body = json.toString().toRequestBody("application/json".toMediaType())
                val request = Request.Builder()
                    .url("$baseUrl/api/devices/pair-client") 
                    .post(body)
                    .build()

                val response = withContext(Dispatchers.IO) { client.newCall(request).execute() }
                val responseBody = response.body?.string()

                if (response.isSuccessful && responseBody != null) {
                    val data = JSONObject(responseBody)
                    val deviceToken = data.getString("device_token")
                    
                    Toast.makeText(this@MainActivity, "Pairing Berhasil! Target Terhubung.", Toast.LENGTH_LONG).show()
                    
                    // Ubah HTTP ke WS, dan HTTPS ke WSS secara otomatis untuk keamanan
                    val wsUrl = baseUrl
                        .replace("https://", "wss://")
                        .replace("http://", "ws://")

                    val serviceIntent = Intent(this@MainActivity, NexusService::class.java).apply {
                        putExtra("SERVER_URL", wsUrl)
                        putExtra("DEVICE_TOKEN", deviceToken)
                    }
                    startForegroundService(serviceIntent)
                    
                } else {
                    val errMsg = try { JSONObject(responseBody ?: "").getString("detail") } catch(e:Exception) { "Gagal Pairing" }
                    Toast.makeText(this@MainActivity, "Gagal: $errMsg", Toast.LENGTH_LONG).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@MainActivity, "Error Jaringan: ${e.message}", Toast.LENGTH_SHORT).show()
            } finally {
                btn.isEnabled = true
                btn.text = "Hubungkan Perangkat"
            }
        }
    }
}
