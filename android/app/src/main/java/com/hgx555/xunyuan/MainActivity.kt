package com.hgx555.xunyuan

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.hgx555.xunyuan.ui.XunyuanApp
import com.hgx555.xunyuan.ui.theme.XunyuanTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            XunyuanTheme {
                XunyuanApp()
            }
        }
    }
}
