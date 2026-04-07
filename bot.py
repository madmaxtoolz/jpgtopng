import io
from PIL import Image
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

TOKEN = "8661076317:AAGqcQqTvKcfnknHQZs2GygCOS3KgWQui68"

user_data = {}

# -------- START --------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["🖼 Convert Files", "📄 Create PDF"],
        ["📏 Check Dimensions"]
    ]

    await update.message.reply_text(
        "🔥 *WELCOME TO MADMAX CONVERTER* 🔥\n⚡ *FAST • POWERFUL • PREMIUM TOOL*",
        parse_mode="Markdown"
    )

    await update.message.reply_text(
        "🚀 Select Mode:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# -------- MODE SELECT --------
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    if user_id not in user_data:
        user_data[user_id] = {}

    if text == "🖼 Convert Files":
        user_data[user_id] = {"mode": "convert", "files": []}
        await update.message.reply_text("📥 Send files (max 10)")

    elif text == "📄 Create PDF":
        user_data[user_id] = {"mode": "pdf", "files": []}
        keyboard = [["A4", "A5", "Original"]]
        await update.message.reply_text(
            "📄 Select PDF Size:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )

    elif text == "📏 Check Dimensions":
        user_data[user_id] = {"mode": "check"}
        await update.message.reply_text("📏 Send any image/file to check dimensions")

    # -------- FORMAT --------
    elif text in ["PNG", "JPG", "WEBP"]:
        user_data[user_id]["format"] = text.lower()
        keyboard = [["Original", "512x512"], ["Custom"]]
        await update.message.reply_text("🎯 Select Dimension:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))

    # -------- DIMENSION --------
    elif text in ["Original", "512x512"]:
        if text == "Original":
            user_data[user_id]["size"] = "original"
        else:
            user_data[user_id]["size"] = (512, 512)

        keyboard = [
            ["1-50KB", "50-100KB"],
            ["100-200KB", "200-400KB"],
            ["400-500KB", "500KB-1MB"],
            ["1MB+"]
        ]

        await update.message.reply_text("📦 Select Size:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))

    elif text == "Custom":
        user_data[user_id]["custom"] = True
        await update.message.reply_text("Enter size like 800x800")

    elif "x" in text:
        try:
            w, h = map(int, text.lower().split("x"))
            user_data[user_id]["size"] = (w, h)
        except:
            return

    # -------- FINAL CONVERT --------
    elif "KB" in text or "MB" in text:
        await process_conversion(update, context)

# -------- FILE HANDLER --------
async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if user_id not in user_data:
        return

    data = user_data[user_id]
    mode = data.get("mode")

    file = None

    if update.message.photo:
        file = await update.message.photo[-1].get_file()
    elif update.message.document:
        file = await update.message.document.get_file()
    else:
        return

    bio = io.BytesIO()
    await file.download_to_memory(bio)
    bio.seek(0)

    try:
        img = Image.open(bio)
    except:
        await update.message.reply_text("❌ Unsupported file")
        return

    # -------- CHECK DIMENSION MODE --------
    if mode == "check":
        await update.message.reply_text(
            f"📏 Width: {img.width}px\n📏 Height: {img.height}px"
        )
        return

    # -------- NORMAL MODES --------
    if len(data["files"]) >= 10:
        await update.message.reply_text("❌ Max 10 files")
        return

    data["files"].append(img.convert("RGB"))

    if mode == "convert":
        keyboard = [["PNG", "JPG", "WEBP"]]
        await update.message.reply_text(
            f"📥 Files: {len(data['files'])}\nSelect Format:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )

    elif mode == "pdf":
        await update.message.reply_text(f"📥 Added {len(data['files'])} files")

# -------- PROCESS --------
async def process_conversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    data = user_data[user_id]

    files = data["files"]
    fmt = data.get("format", "png")
    size = data.get("size", "original")

    count = 1

    for img in files:
        if size != "original":
            img = img.resize(size)

        output = io.BytesIO()
        img.save(output, format=fmt.upper())
        output.seek(0)

        filename = f"MADMAX{str(count).zfill(2)}.{fmt}"

        await update.message.reply_document(
            output,
            filename=filename,
            caption="⚡ *MADE BY MADMAX* ⚡",
            parse_mode="Markdown"
        )

        count += 1

    user_data[user_id]["files"] = []

# -------- MAIN --------
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, handle_file))
    app.add_handler(MessageHandler(filters.TEXT, handle_text))

    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()