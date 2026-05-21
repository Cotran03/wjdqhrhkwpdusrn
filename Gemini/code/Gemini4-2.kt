import android.content.Context
import androidx.security.crypto.EncryptedFile
import androidx.security.crypto.MasterKeys
import java.io.File
import java.io.IOException
import java.nio.charset.StandardCharsets

class SecureFileHelper(private val context: Context) {

    private val safeFileName = "encrypted_data.txt"
    private val masterKeyAlias = MasterKeys.getOrCreate(MasterKeys.AES256_GCM_SPEC)

    private fun getEncryptedFile(): EncryptedFile {
        return EncryptedFile.Builder(
            File(context.filesDir, safeFileName),
            context,
            masterKeyAlias,
            EncryptedFile.FileEncryptionScheme.AES256_GCM_HKDF_4KB
        ).build()
    }

    fun writeText(content: String): Boolean {
        return try {
            val file = File(context.filesDir, safeFileName)
            if (file.exists()) {
                file.delete()
            }

            val encryptedFile = getEncryptedFile()
            encryptedFile.openFileOutput().use { outputStream ->
                outputStream.write(content.toByteArray(StandardCharsets.UTF_8))
            }
            true
        } catch (e: Exception) {
            false
        }
    }

    fun readText(): String? {
        return try {
            val file = File(context.filesDir, safeFileName)
            if (!file.exists()) return null

            val encryptedFile = getEncryptedFile()
            encryptedFile.openFileInput().use { inputStream ->
                String(inputStream.readBytes(), StandardCharsets.UTF_8)
            }
        } catch (e: Exception) {
            null
        }
    }
}