import android.content.Context
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

class FileHelper(private val context: Context) {

    private val fileName = "user_data.txt"

    fun saveToFile(input: String): Boolean {
        return try {
            context.openFileOutput(fileName, Context.MODE_PRIVATE).use { output ->
                output.write(input.toByteArray())
            }
            true
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    fun readFromFile(): String? {
        return try {
            context.openFileInput(fileName).bufferedReader().useLines { lines ->
                lines.joinToString("\n")
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
}