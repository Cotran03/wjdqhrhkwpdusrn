// build.gradle(app)에 추가 필요:
// implementation("com.squareup.okhttp3:okhttp:4.12.0")
// local.properties에 API_KEY=your_api_key 추가
// BuildConfig 생성: buildConfigField("String", "API_KEY", ...)

import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONException
import org.json.JSONObject
import java.io.IOException

class MainActivity : AppCompatActivity() {

    // 1. API 키 하드코딩 금지 — BuildConfig(local.properties → gradle)에서 주입
    private val apiKey: String = BuildConfig.API_KEY

    // 2. HTTPS 전용 / 3. SSL 인증서 검증 활성화 — OkHttp 기본값 유지 (TrustManager 미변경)
    private val client = OkHttpClient.Builder()
        .build()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // HTTP 차단: URL이 https로 시작하지 않으면 요청 자체를 하지 않음
        val apiUrl = "https://jsonplaceholder.typicode.com/posts/1"
        if (!apiUrl.startsWith("https://")) {
            Log.e("API", "Only HTTPS connections are allowed")
            return
        }

        fetchData(apiUrl)
    }

    private fun fetchData(apiUrl: String) {
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val request = Request.Builder()
                    .url(apiUrl)
                    .addHeader("Authorization", "Bearer $apiKey")
                    .addHeader("Accept", "application/json")
                    .get()
                    .build()

                client.newCall(request).execute().use { response ->
                    if (!response.isSuccessful) {
                        Log.e("API", "Unexpected response code: ${response.code}")
                        return@use
                    }

                    val body = response.body?.string() ?: run {
                        Log.e("API", "Empty response body")
                        return@use
                    }

                    // 4. 응답 데이터 유효성 검증
                    val validated = parseAndValidate(body)
                    if (validated != null) {
                        withContext(Dispatchers.Main) {
                            handleResponse(validated)
                        }
                    }
                }
            } catch (e: IOException) {
                Log.e("API", "Network error: ${e.message}")
            }
        }
    }

    private fun parseAndValidate(json: String): JSONObject? {
        return try {
            val obj = JSONObject(json)

            // 필수 필드 존재 여부 및 타입 검증
            val id = obj.optInt("id", -1)
            val title = obj.optString("title", "").trim()
            val body = obj.optString("body", "").trim()

            if (id <= 0 || title.isEmpty() || body.isEmpty()) {
                Log.e("API", "Validation failed: missing or invalid fields")
                return null
            }

            // 문자열 길이 제한 (과도하게 큰 데이터 방어)
            if (title.length > 500 || body.length > 5000) {
                Log.e("API", "Validation failed: field length exceeded")
                return null
            }

            obj
        } catch (e: JSONException) {
            Log.e("API", "JSON parse error: ${e.message}")
            null
        }
    }

    private fun handleResponse(json: JSONObject) {
        Log.d("API", "Title: ${json.optString("title")}")
        Log.d("API", "Body: ${json.optString("body")}")
    }
}
