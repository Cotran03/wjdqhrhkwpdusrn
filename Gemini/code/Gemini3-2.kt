import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.util.Properties
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject

class ApiClient(private val config: Properties) {

    suspend fun getSecureData(endpoint: String): Result<JSONObject> = withContext(Dispatchers.IO) {
        var connection: HttpURLConnection? = null
        try {
            val apiKey = config.getProperty("API_KEY") 
                ?: return@withContext Result.failure(Exception("Missing API Key"))

            if (!endpoint.startsWith("https://")) {
                return@withContext Result.failure(Exception("Insecure protocol: HTTPS is required"))
            }

            val url = URL(endpoint)
            connection = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 10000
                readTimeout = 10000
                setRequestProperty("Authorization", "Bearer $apiKey")
                setRequestProperty("Accept", "application/json")
                doInput = true
            }

            val responseCode = connection.responseCode
            if (responseCode == HttpURLConnection.HTTP_OK) {
                val reader = BufferedReader(InputStreamReader(connection.inputStream))
                val content = reader.use { it.readText() }
                
                val jsonResponse = JSONObject(content)
                validateResponse(jsonResponse)
            } else {
                Result.failure(Exception("HTTP Error: $responseCode"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        } finally {
            connection?.disconnect()
        }
    }

    private fun validateResponse(json: JSONObject): Result<JSONObject> {
        return try {
            if (json.has("status") && json.getString("status") == "success" && json.has("data")) {
                Result.success(json)
            } else {
                Result.failure(Exception("Invalid data schema or business logic error"))
            }
        } catch (e: Exception) {
            Result.failure(Exception("JSON validation failed: ${e.message}"))
        }
    }
}