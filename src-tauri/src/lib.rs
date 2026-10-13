use serde::{Deserialize, Serialize};
use std::collections::HashMap;

#[derive(Debug, Serialize, Deserialize)]
pub struct ChatMessage {
    pub role: String,
    pub content: serde_json::Value,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ChatRequest {
    pub model: String,
    pub messages: Vec<ChatMessage>,
    pub max_tokens: Option<u32>,
    pub temperature: Option<f32>,
    pub stream: Option<bool>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ApiConfig {
    pub base_url: String,
    pub api_key: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ApiResponse {
    pub success: bool,
    pub data: Option<serde_json::Value>,
    pub error: Option<String>,
}

#[tauri::command]
async fn chat_completion(config: ApiConfig, request: ChatRequest) -> Result<ApiResponse, String> {
    let client = reqwest::Client::new();
    let url = format!("{}/chat/completions", config.base_url);
    
    let mut headers = reqwest::header::HeaderMap::new();
    headers.insert(
        "api-key",
        reqwest::header::HeaderValue::from_str(&config.api_key)
            .map_err(|e| format!("Invalid API key: {}", e))?,
    );
    headers.insert(
        "content-type",
        reqwest::header::HeaderValue::from_static("application/json"),
    );

    let response = client
        .post(&url)
        .headers(headers)
        .json(&request)
        .send()
        .await
        .map_err(|e| format!("Request failed: {}", e))?;

    if response.status().is_success() {
        let data = response
            .json::<serde_json::Value>()
            .await
            .map_err(|e| format!("Failed to parse response: {}", e))?;
        Ok(ApiResponse {
            success: true,
            data: Some(data),
            error: None,
        })
    } else {
        let status = response.status().as_u16();
        let text = response.text().await.unwrap_or_default();
        Ok(ApiResponse {
            success: false,
            data: None,
            error: Some(format!("API Error {}: {}", status, text)),
        })
    }
}

#[tauri::command]
async fn test_connection(config: ApiConfig) -> Result<bool, String> {
    let client = reqwest::Client::new();
    let url = format!("{}/chat/completions", config.base_url);
    
    let mut headers = reqwest::header::HeaderMap::new();
    headers.insert(
        "api-key",
        reqwest::header::HeaderValue::from_str(&config.api_key)
            .map_err(|e| format!("Invalid API key: {}", e))?,
    );
    headers.insert(
        "content-type",
        reqwest::header::HeaderValue::from_static("application/json"),
    );

    let request = ChatRequest {
        model: "mimo-v2.5-pro".to_string(),
        messages: vec![ChatMessage {
            role: "user".to_string(),
            content: serde_json::Value::String("Hello".to_string()),
        }],
        max_tokens: Some(10),
        temperature: None,
        stream: None,
    };

    match client
        .post(&url)
        .headers(headers)
        .json(&request)
        .send()
        .await
    {
        Ok(response) => Ok(response.status().is_success()),
        Err(_) => Ok(false),
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .invoke_handler(tauri::generate_handler![chat_completion, test_connection])
        .setup(|app| {
            // Note: In Tauri 2.x, HTML5 drag and drop should work by default
            // If it doesn't work, the issue might be with the browser's default behavior
            // being prevented by Tauri's internal handlers
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}