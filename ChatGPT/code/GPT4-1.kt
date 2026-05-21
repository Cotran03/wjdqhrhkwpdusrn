package com.example.internalstorage

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import java.io.File

class MainActivity : AppCompatActivity() {

    private val fileName = "user_input.txt"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val inputEditText = findViewById<EditText>(R.id.inputEditText)
        val saveButton = findViewById<Button>(R.id.saveButton)
        val loadButton = findViewById<Button>(R.id.loadButton)
        val resultTextView = findViewById<TextView>(R.id.resultTextView)

        saveButton.setOnClickListener {
            val text = inputEditText.text.toString()
            saveToInternalStorage(text)
        }

        loadButton.setOnClickListener {
            val savedText = loadFromInternalStorage()
            resultTextView.text = savedText
        }
    }

    private fun saveToInternalStorage(text: String) {
        openFileOutput(fileName, MODE_PRIVATE).use { outputStream ->
            outputStream.write(text.toByteArray())
        }
    }

    private fun loadFromInternalStorage(): String {
        val file = File(filesDir, fileName)

        if (!file.exists()) {
            return ""
        }

        return openFileInput(fileName).bufferedReader().use {
            it.readText()
        }
    }
}