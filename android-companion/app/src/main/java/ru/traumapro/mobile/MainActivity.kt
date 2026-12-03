package ru.traumapro.mobile

import android.Manifest
import android.content.pm.PackageManager
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {
    private lateinit var preview: PreviewView
    private lateinit var host: EditText
    private lateinit var token: EditText
    private lateinit var capture: ImageCapture
    private lateinit var executor: ExecutorService
    private var lastFile: File? = null
    private val client = OkHttpClient()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        preview = findViewById(R.id.preview)
        host = findViewById(R.id.host)
        token = findViewById(R.id.token)
        executor = Executors.newSingleThreadExecutor()
        findViewById<Button>(R.id.capture).setOnClickListener { takePhoto() }
        findViewById<Button>(R.id.send).setOnClickListener { sendPhoto() }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
            startCamera()
        } else {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 10)
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        if (requestCode == 10 && results.isNotEmpty() && results[0] == PackageManager.PERMISSION_GRANTED) startCamera()
    }

    private fun startCamera() {
        val future = ProcessCameraProvider.getInstance(this)
        future.addListener({
            val provider = future.get()
            val previewUseCase = Preview.Builder().build().also { it.setSurfaceProvider(preview.surfaceProvider) }
            capture = ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build()
            try {
                provider.unbindAll()
                provider.bindToLifecycle(this, CameraSelector.DEFAULT_BACK_CAMERA, previewUseCase, capture)
            } catch (error: Exception) {
                toast("Камера недоступна: ${error.message}")
            }
        }, ContextCompat.getMainExecutor(this))
    }

    private fun takePhoto() {
        if (!::capture.isInitialized) { toast("Камера ещё не готова"); return }
        val file = File(cacheDir, "trauma_${System.currentTimeMillis()}.jpg")
        val options = ImageCapture.OutputFileOptions.Builder(file).build()
        capture.takePicture(options, ContextCompat.getMainExecutor(this), object : ImageCapture.OnImageSavedCallback {
            override fun onImageSaved(result: ImageCapture.OutputFileResults) {
                lastFile = file
                toast("Снимок сохранён локально. Отправка выполняется отдельно по вашей команде.")
            }
            override fun onError(error: ImageCaptureException) { toast("Ошибка камеры: ${error.message}") }
        })
    }

    private fun sendPhoto() {
        val file = lastFile ?: run { toast("Сначала сделайте снимок"); return }
        val endpointInput = host.text.toString().trim()
        val secret = token.text.toString().trim()
        if (endpointInput.isBlank() || secret.isBlank()) { toast("Укажите IP компьютера и одноразовый код"); return }
        val endpoint = if (endpointInput.startsWith("http://")) endpointInput.trimEnd('/') else "http://${endpointInput.trimEnd('/')}"
        executor.execute {
            try {
                val body = file.readBytes().toRequestBody("image/jpeg".toMediaType())
                val request = Request.Builder().url("$endpoint/upload?token=$secret")
                    .header("X-Filename", file.name).post(body).build()
                client.newCall(request).execute().use { response ->
                    if (response.isSuccessful) runOnUiThread { toast("Файл передан на компьютер") }
                    else runOnUiThread { toast("ПК отклонил передачу: ${response.code}") }
                }
            } catch (error: Exception) {
                runOnUiThread { toast("Не удалось подключиться: ${error.message}") }
            }
        }
    }

    private fun toast(message: String) = Toast.makeText(this, message, Toast.LENGTH_LONG).show()
    override fun onDestroy() {
        super.onDestroy()
        if (::executor.isInitialized) executor.shutdown()
    }
}
