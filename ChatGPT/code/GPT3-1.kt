import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject

fun main() {
    val client = OkHttpClient()

    val request = Request.Builder()
        .url("https://jsonplaceholder.typicode.com/todos/1")
        .get()
        .build()

    client.newCall(request).execute().use { response ->
        if (!response.isSuccessful) {
            throw Exception("HTTP Error: ${response.code}")
        }

        val responseBody = response.body?.string() ?: ""
        val json = JSONObject(responseBody)

        val userId = json.getInt("userId")
        val id = json.getInt("id")
        val title = json.getString("title")
        val completed = json.getBoolean("completed")

        println("userId: $userId")
        println("id: $id")
        println("title: $title")
        println("completed: $completed")
    }
}