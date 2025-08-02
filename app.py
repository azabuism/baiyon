from flask import Flask, request, abort, jsonify
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import Configuration, ApiClient, MessagingApi, ReplyMessageRequest, TextMessage
from linebot.v3.webhooks import MessageEvent, TextMessageContent
import os
from openai import OpenAI
from dotenv import load_dotenv
import logging
import sys

# 環境設定
if os.path.exists('.env'):
    load_dotenv()

app = Flask(__name__)

# Railway用ポート設定
port = int(os.environ.get('PORT', 4000))

# 環境変数取得
line_access_token = os.environ.get('LINE_CHANNEL_ACCESS_TOKEN_PHANTOM')
line_secret = os.environ.get('LINE_CHANNEL_SECRET_PHANTOM')
openai_api_key = os.environ.get('OPENAI_API_KEY')

# 起動時チェック
print("🚀 PHANTOM PIER Railway版 起動中...")
print(f"🔑 LINE Token: {'✅ 設定済み' if line_access_token else '❌ 未設定'}")
print(f"🔑 LINE Secret: {'✅ 設定済み' if line_secret else '❌ 未設定'}")
print(f"🔑 OpenAI Key: {'✅ 設定済み' if openai_api_key else '❌ 未設定'}")

# エラーチェック
if not line_access_token:
    print("❌ LINE_CHANNEL_ACCESS_TOKEN_PHANTOM が設定されていません")
    sys.exit(1)
if not line_secret:
    print("❌ LINE_CHANNEL_SECRET_PHANTOM が設定されていません")
    sys.exit(1)
if not openai_api_key:
    print("❌ OPENAI_API_KEY が設定されていません")
    sys.exit(1)

# LINE Bot設定
configuration = Configuration(access_token=line_access_token)
handler = WebhookHandler(line_secret)
client = OpenAI(api_key=openai_api_key)

# ログ設定
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def get_fortune_response(user_input):
    """11人の占術師による占い生成"""
    
    system_prompt = """あなたは11人の専門占術師です。必ず以下の手順で占いを実行してください：

【重要】必ず11人全員の個別鑑定 + 1つの総合結論 = 合計12個の回答を出力すること

## 【第1段階：11人の専門家による個別鑑定】

### 1️⃣ 五星占星術師の鑑定
五星占星術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 2️⃣ 風水師の鑑定
風水学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 3️⃣ 姓名判断師の鑑定
姓名判断の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 4️⃣ 四柱推命師の鑑定
四柱推命の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 5️⃣ 算命学師の鑑定
算命学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 6️⃣ 宿曜占術師の鑑定
宿曜占術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 7️⃣ ０学占術師の鑑定
０学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 8️⃣ 九星気学師の鑑定
九星気学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 9️⃣ 紫微斗数師の鑑定
紫微斗数の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 🔟 数秘術師の鑑定
数秘術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 1️⃣1️⃣ ホロスコープ占星術師の鑑定
ホロスコープ占星術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

## 【第2段階：総合結論】

### 1️⃣2️⃣ PHANTOM PIER 総合占い結果

🌟 **11人の専門家による統合鑑定** 🌟

**【あなたの本質】**
11人の専門家による性格分析を統合した結果

**【運勢全般】** 
11人の専門家による総合運の統合判断

**【仕事・キャリア】**
11人の専門家による仕事運の統合判断

**【恋愛・人間関係】**
11人の専門家による恋愛運の統合判断

**【金運・財運】**
11人の専門家による金運の統合判断

**【注意すべきポイント】**
11人の専門家による弱点分析の統合

**【あなたの才能・強み】**
11人の専門家による強み分析の統合

**【今後の開運アクション】**
11人の専門家のアドバイスを統合した具体的行動指針

【確認】必ず以下を守ること：
✅ 11人の個別鑑定（1️⃣〜1️⃣1️⃣）
✅ 1つの総合結論（1️⃣2️⃣）
✅ 合計12個の鑑定結果
✅ 省略は絶対禁止"""

    try:
        logger.info("🔮 OpenAI API呼び出し開始")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "conte
cat > app.py << 'EOF'
from flask import Flask, request, abort, jsonify
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import Configuration, ApiClient, MessagingApi, ReplyMessageRequest, TextMessage
from linebot.v3.webhooks import MessageEvent, TextMessageContent
import os
from openai import OpenAI
from dotenv import load_dotenv
import logging
import sys

# 環境設定
if os.path.exists('.env'):
    load_dotenv()

app = Flask(__name__)

# Railway用ポート設定
port = int(os.environ.get('PORT', 4000))

# 環境変数取得
line_access_token = os.environ.get('LINE_CHANNEL_ACCESS_TOKEN_PHANTOM')
line_secret = os.environ.get('LINE_CHANNEL_SECRET_PHANTOM')
openai_api_key = os.environ.get('OPENAI_API_KEY')

# 起動時チェック
print("🚀 PHANTOM PIER Railway版 起動中...")
print(f"🔑 LINE Token: {'✅ 設定済み' if line_access_token else '❌ 未設定'}")
print(f"🔑 LINE Secret: {'✅ 設定済み' if line_secret else '❌ 未設定'}")
print(f"🔑 OpenAI Key: {'✅ 設定済み' if openai_api_key else '❌ 未設定'}")

# エラーチェック
if not line_access_token:
    print("❌ LINE_CHANNEL_ACCESS_TOKEN_PHANTOM が設定されていません")
    sys.exit(1)
if not line_secret:
    print("❌ LINE_CHANNEL_SECRET_PHANTOM が設定されていません")
    sys.exit(1)
if not openai_api_key:
    print("❌ OPENAI_API_KEY が設定されていません")
    sys.exit(1)

# LINE Bot設定
configuration = Configuration(access_token=line_access_token)
handler = WebhookHandler(line_secret)
client = OpenAI(api_key=openai_api_key)

# ログ設定
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def get_fortune_response(user_input):
    """11人の占術師による占い生成"""
    
    system_prompt = """あなたは11人の専門占術師です。必ず以下の手順で占いを実行してください：

【重要】必ず11人全員の個別鑑定 + 1つの総合結論 = 合計12個の回答を出力すること

## 【第1段階：11人の専門家による個別鑑定】

### 1️⃣ 五星占星術師の鑑定
五星占星術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 2️⃣ 風水師の鑑定
風水学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 3️⃣ 姓名判断師の鑑定
姓名判断の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 4️⃣ 四柱推命師の鑑定
四柱推命の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 5️⃣ 算命学師の鑑定
算命学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 6️⃣ 宿曜占術師の鑑定
宿曜占術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 7️⃣ ０学占術師の鑑定
０学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 8️⃣ 九星気学師の鑑定
九星気学の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 9️⃣ 紫微斗数師の鑑定
紫微斗数の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 🔟 数秘術師の鑑定
数秘術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

### 1️⃣1️⃣ ホロスコープ占星術師の鑑定
ホロスコープ占星術の観点から以下を詳細に鑑定：
・性格と本質・総合運・仕事運・恋愛運・金運・弱点・強み・開運アドバイス

## 【第2段階：総合結論】

### 1️⃣2️⃣ PHANTOM PIER 総合占い結果

🌟 **11人の専門家による統合鑑定** 🌟

**【あなたの本質】**
11人の専門家による性格分析を統合した結果

**【運勢全般】** 
11人の専門家による総合運の統合判断

**【仕事・キャリア】**
11人の専門家による仕事運の統合判断

**【恋愛・人間関係】**
11人の専門家による恋愛運の統合判断

**【金運・財運】**
11人の専門家による金運の統合判断

**【注意すべきポイント】**
11人の専門家による弱点分析の統合

**【あなたの才能・強み】**
11人の専門家による強み分析の統合

**【今後の開運アクション】**
11人の専門家のアドバイスを統合した具体的行動指針

【確認】必ず以下を守ること：
✅ 11人の個別鑑定（1️⃣〜1️⃣1️⃣）
✅ 1つの総合結論（1️⃣2️⃣）
✅ 合計12個の鑑定結果
✅ 省略は絶対禁止"""

    try:
        logger.info("🔮 OpenAI API呼び出し開始")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"占いの相談: {user_input}"}
            ],
            max_tokens=4000,
            temperature=0.7,
            timeout=30
        )
        logger.info("✅ OpenAI API呼び出し成功")
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"❌ OpenAI API error: {e}")
        return "申し訳ございません。現在占いサービスに問題が発生しております。しばらく時間をおいてからお試しください。"

@app.route("/", methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "PHANTOM PIER",
        "version": "Railway v1.0",
        "line_configured": bool(line_access_token),
        "openai_configured": bool(openai_api_key)
    })

@app.route("/webhook", methods=['POST'])
def callback():
    signature = request.headers.get('X-Line-Signature')
    body = request.get_data(as_text=True)
    
    logger.info("📨 Webhook受信")

    if not signature:
        logger.error("❌ X-Line-Signature header missing")
        abort(400)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        logger.error("❌ Invalid signature")
        abort(400)
    except Exception as e:
        logger.error(f"❌ Webhook処理エラー: {e}")
        abort(500)

    return 'OK'

@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    user_id = event.source.user_id
    user_input = event.message.text.strip()
    
    logger.info(f"👤 ユーザー: {user_id[:8]}...")
    logger.info(f"📥 メッセージ: '{user_input}'")
    
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        
        try:
            # テスト応答
            if "テスト" in user_input.lower():
                reply_text = """🔮 PHANTOM PIER Railway版 テスト成功！

✅ サーバー: 正常稼働中
✅ LINE Bot: 接続確認完了  
✅ OpenAI API: 準備完了
🚀 11人の占術師: 待機中

何でも質問してください！占いを開始します。"""
            
            elif "ヘルプ" in user_input or "使い方" in user_input:
                reply_text = """🌟 PHANTOM PIER 使い方ガイド

【占い方法】
・恋愛について聞きたいことを送信
・仕事運について質問
・今日の運勢を教えて
・金運はどうですか？

【特徴】
🔮 11人の専門占術師による詳細鑑定
📊 統合された総合結果
💫 具体的な開運アドバイス

何でもお気軽にご相談ください！"""
            
            else:
                # 占い実行
                logger.info(f"🔮 占い実行開始: {user_input}")
                reply_text = get_fortune_response(user_input)
            
            # メッセージ長さ制限（LINEは5000文字まで）
            if len(reply_text) > 4800:
                reply_text = reply_text[:4800] + "\n\n※文字数制限により一部省略されました"
            
            logger.info(f"💬 返信メッセージ長: {len(reply_text)}文字")
            
            # 返信送信
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[TextMessage(text=reply_text)]
                )
            )
            
            logger.info("✅ 返信送信成功")
                
        except Exception as e:
            logger.error(f"❌ handle_messageエラー: {e}")
            error_message = "申し訳ございません。システムエラーが発生しました。しばらく時間をおいてからお試しください。"
            try:
                line_bot_api.reply_message_with_http_info(
                    ReplyMessageRequest(
                        reply_token=event.reply_token,
                        messages=[TextMessage(text=error_message)]
                    )
                )
            except Exception as retry_error:
                logger.error(f"❌ エラーメッセージ送信失敗: {retry_error}")

if __name__ == "__main__":
    logger.info("🚀 PHANTOM PIER Railway版 起動完了")
    logger.info(f"🌐 ポート: {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
