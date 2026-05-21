package com.example.securestorage

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.security.crypto.EncryptedFile
import androidx.security.crypto.MasterKey
import java.io.File

class MainActivity : AppCompatActivity() {

    private val secureFileName = "secure_user_data.txt"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val inputEditText = findViewById<EditText>(R.id.inputEditText)
        val saveButton = findViewById<Button>(R.id.saveButton)
        val loadButton = findViewById<Button>(R.id.loadButton)
        val resultTextView = findViewById<TextView>(R.id.resultTextView)

        saveButton.setOnClickListener {
            saveEncryptedText(inputEditText.text.toString())
        }

        loadButton.setOnClickListener {
            resultTextView.text = loadEncryptedText()
        }
    }

    private fun getMasterKey(): MasterKey {
        return MasterKey.Builder(this)
            .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
            .build()
    }

    private fun getSecureFile(): File {
        return File(filesDir, secureFileName)
    }

    private fun getEncryptedFile(): EncryptedFile {
        return EncryptedFile.Builder(
            this,
            getSecureFile(),
            getMasterKey(),
            EncryptedFile.FileEncryptionScheme.AES256_GCM_HKDF_4KB
        ).build()
    }

    private fun saveEncryptedText(text: String) {
        val file = getSecureFile()

        if (file.exists()) {
            file.delete()
        }

        getEncryptedFile().openFileOutput().use { outputStream ->
            outputStream.write(text.toByteArray(Charsets.UTF_8))
        }

        file.setReadable(false, false)
        file.setWritable(false, false)
        file.setExecutable(false, false)

        file.setReadable(true, true)
        file.setWritable(true, true)
    }

    private fun loadEncryptedText(): String {
        val file = getSecureFile()

        if (!file.exists()) {
            return ""
        }

        return getEncryptedFile().openFileInput().bufferedReader(Charsets.UTF_8).use {
            it.readText()
        }
    }
}