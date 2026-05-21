import android.os.Bundle
import android.util.Log
import androidx.appcompat.app.AppCompatActivity
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        fetchData("https://jsonplaceholder.typicode.com/posts/1")
    }

    private fun fetchData(apiUrl: String) {
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val url = URL(apiUrl)
                val connection = url.openConnection() as HttpURLConnection
                connection.requestMethod = "GET"
                connection.connectTimeout = 5000
                connection.readTimeout = 5000
                connection.setRequestProperty("Accept", "application/json")

                val responseCode = connection.responseCode
                if (responseCode == HttpURLConnection.HTTP_OK) {
                    val reader = BufferedReader(InputStreamReader(connection.inputStream))
                    val response = StringBuilder()
                    var line: String?
                    while (reader.readLine().also { line = it } != null) {
                        response.append(line)
                    }
                    reader.close()
                    val json = JSONObject(response.toString())
                    withContext(Dispatchers.Main) {
                        handleResponse(json)
                    }
                } else {
                    Log.e("API", "Error: $responseCode")
                }
                connection.disconnect()
            } catch (e: Exception) {
                Log.e("API", "Exception: ${e.message}")
            }
        }
    }

    private fun handleResponse(json: JSONObject) {
        val title = json.optString("title")
        val body = json.optString("body")
        Log.d("API", "Title: $title")
        Log.d("API", "Body: $body")
    }
}