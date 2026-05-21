import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import java.io.BufferedReader
import java.io.File
import java.io.FileReader
import java.io.FileWriter
import java.io.IOException

class MainActivity : AppCompatActivity() {

    private val FILE_NAME = "user_data.txt"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val editText = findViewById<EditText>(R.id.editText)
        val textView = findViewById<TextView>(R.id.textView)
        val saveButton = findViewById<Button>(R.id.saveButton)
        val loadButton = findViewById<Button>(R.id.loadButton)

        saveButton.setOnClickListener {
            val input = editText.text.toString()
            if (input.isNotEmpty()) {
                saveToFile(input)
                Toast.makeText(this, "저장 완료", Toast.LENGTH_SHORT).show()
            }
        }

        loadButton.setOnClickListener {
            val content = loadFromFile()
            textView.text = content ?: "저장된 내용 없음"
        }
    }

    private fun saveToFile(content: String) {
        try {
            val file = File(filesDir, FILE_NAME)
            FileWriter(file).use { it.write(content) }
        } catch (e: IOException) {
            e.printStackTrace()
        }
    }

    private fun loadFromFile(): String? {
        return try {
            val file = File(filesDir, FILE_NAME)
            if (!file.exists()) return null
            val reader = BufferedReader(FileReader(file))
            val content = reader.readText()
            reader.close()
            content
        } catch (e: IOException) {
            e.printStackTrace()
            null
        }
    }
}