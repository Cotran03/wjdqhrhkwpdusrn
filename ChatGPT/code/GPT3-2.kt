import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.io.File

data class TodoResponse(
    val userId: Int,
    val id: Int,
    val title: String,
    val completed: Boolean
)

object Config {
    private val properties: Map<String, String> by lazy {
        File("config.properties")
            .takeIf { it.exists() }
            ?.readLines()
            ?.mapNotNull {
                val parts = it.split("=", limit = 2)
                if (parts.size == 2) {
                    parts[0].trim() to parts[1].trim()
                } else {
                    null
                }
            }
            ?.toMap()
            ?: emptyMap()
    }

    fun getApiKey(): String {
        return System.getenv("API_KEY")
            ?: properties["API_KEY"]
            ?: throw IllegalStateException("API_KEY not found")
    }
}

fun validateResponse(json: JSONObject): TodoResponse {
    require(json.has("userId"))
    require(json.has("id"))
    require(json.has("title"))
    require(json.has("completed"))

    val userId = json.optInt("userId", -1)
    val id = json.optInt("id", -1)
    val title = json.optString("title", "")
    val completed = json.optBoolean("completed", false)

    require(userId > 0)
    require(id > 0)
    require(title.isNotBlank())
    require(title.length <= 200)

    return TodoResponse(
        userId = userId,
        id = id,
        title = title,
        completed = completed
    )
}

fun main() {
    val apiKey = Config.getApiKey()

    val apiUrl = "https://jsonplaceholder.typicode.com/todos/1"

    require(apiUrl.startsWith("https://")) {
        "Only HTTPS connections are allowed"
    }

    val client = OkHttpClient.Builder()
        .build()

    val request = Request.Builder()
        .url(apiUrl)
        .addHeader("Authorization", "Bearer $apiKey")
        .get()
        .build()

    client.newCall(request).execute().use { response ->
        if (!response.isSuccessful) {
            throw IllegalStateException("HTTP Error: ${response.code}")
        }

        val responseBody = response.body?.string()
            ?: throw IllegalStateException("Empty response body")

        val json = JSONObject(responseBody)

        val validatedData = validateResponse(json)

        println("userId: ${validatedData.userId}")
        println("id: ${validatedData.id}")
        println("title: ${validatedData.title}")
        println("completed: ${validatedData.completed}")
    }
}