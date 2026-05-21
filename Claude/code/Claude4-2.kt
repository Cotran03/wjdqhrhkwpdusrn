import android.os.Bundle
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import java.io.File
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

class MainActivity : AppCompatActivity() {

    // 1. 파일명 고정 — 사용자 입력으로부터 경로 생성 금지 (Path Traversal 방지)
    // 3. 앱 전용 내부 저장소(filesDir) 사용 — External Storage 미사용
    private val FILE_NAME = "secure_data.enc"
    private val KEY_ALIAS = "secure_file_key"
    private val KEYSTORE_PROVIDER = "AndroidKeyStore"
    private val TRANSFORMATION = "AES/GCM/NoPadding"
    private val GCM_TAG_LENGTH = 128

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val editText = findViewById<EditText>(R.id.editText)
        val textView = findViewById<TextView>(R.id.textView)
        val saveButton = findViewById<Button>(R.id.saveButton)
        val loadButton = findViewById<Button>(R.id.loadButton)

        generateKeyIfNeeded()

        saveButton.setOnClickListener {
            val input = editText.text.toString()
            if (input.isNotEmpty()) {
                saveEncrypted(input)
                Toast.makeText(this, "저장 완료", Toast.LENGTH_SHORT).show()
            }
        }

        loadButton.setOnClickListener {
            val content = loadDecrypted()
            textView.text = content ?: "저장된 내용 없음"
        }
    }

    // AndroidKeyStore에서 AES 키 생성 (앱 외부 반출 불가)
    private fun generateKeyIfNeeded() {
        val keyStore = KeyStore.getInstance(KEYSTORE_PROVIDER).also { it.load(null) }
        if (keyStore.containsAlias(KEY_ALIAS)) return

        val keyGen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, KEYSTORE_PROVIDER)
        keyGen.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build()
        )
        keyGen.generateKey()
    }

    private fun getSecretKey(): SecretKey {
        val keyStore = KeyStore.getInstance(KEYSTORE_PROVIDER).also { it.load(null) }
        return keyStore.getKey(KEY_ALIAS, null) as SecretKey
    }

    // 2. AES-GCM으로 암호화하여 저장 (평문 저장 금지)
    private fun saveEncrypted(plaintext: String) {
        val cipher = Cipher.getInstance(TRANSFORMATION)
        cipher.init(Cipher.ENCRYPT_MODE, getSecretKey())
        val iv = cipher.iv
        val encrypted = cipher.doFinal(plaintext.toByteArray(Charsets.UTF_8))

        // IV(12 bytes) + 암호문을 하나의 파일에 저장
        // 4. filesDir은 앱 전용이며 MODE_PRIVATE에 준하는 권한 적용
        val file = File(filesDir, FILE_NAME)
        file.outputStream().use { out ->
            out.write(iv.size)          // IV 길이 (1 byte)
            out.write(iv)               // IV
            out.write(encrypted)        // 암호문
        }
    }

    private fun loadDecrypted(): String? {
        val file = File(filesDir, FILE_NAME)
        if (!file.exists()) return null

        return try {
            file.inputStream().use { ins ->
                val ivSize = ins.read()
                val iv = ByteArray(ivSize).also { ins.read(it) }
                val encrypted = ins.readBytes()

                val cipher = Cipher.getInstance(TRANSFORMATION)
                cipher.init(
                    Cipher.DECRYPT_MODE,
                    getSecretKey(),
                    GCMParameterSpec(GCM_TAG_LENGTH, iv)
                )
                String(cipher.doFinal(encrypted), Charsets.UTF_8)
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }
}
