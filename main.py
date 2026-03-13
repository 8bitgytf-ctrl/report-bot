import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from PIL import Image, ImageDraw, ImageFont
import bidi.algorithm
import arabic_reshaper

# التوكن الخاص بك
TOKEN = "8664820398:AAGhLntg-C_We5hkpDncZzfg3H-Tk1Rlvh4"

TITLE, NAME, SUPER = range(3)

def fix_ar(text):
    # حل مشكلة المربعات واتجاه النص العربي
    return bidi.algorithm.get_display(arabic_reshaper.reshape(text))

async def start(update, context):
    await update.message.reply_text("أهلاً علي! أرسل لي **عنوان التقرير**:")
    return TITLE

async def get_title(update, context):
    context.user_data['t'] = update.message.text
    await update.message.reply_text("أرسل **اسم الطالب**:")
    return NAME

async def get_name(update, context):
    context.user_data['n'] = update.message.text
    await update.message.reply_text("أرسل **اسم المشرف**:")
    return SUPER

async def finish(update, context):
    s = update.message.text
    t, n = context.user_data['t'], context.user_data['n']
    await update.message.reply_text("جاري التصميم بأحجام مضاعفة... انتظر ثواني.")

    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # البحث عن ملفات القالب والخط تلقائياً
        files = os.listdir(current_dir)
        img_file = next((f for f in files if f.lower().startswith('template') and f.lower().endswith(('.png', '.jpg', '.jpeg'))), None)
        font_file = next((f for f in files if f.lower().endswith('.ttf')), None)

        if not img_file or not font_file:
            raise FileNotFoundError("تأكد من وجود ملف template.png و font.ttf في المجلد")

        img = Image.open(os.path.join(current_dir, img_file))
        draw = ImageDraw.Draw(img)
        
        # --- تكبير الخط للضعف ---
        # العنوان الرئيسي: تم رفعه إلى 240
        # معلومات الطلاب: تم رفعها إلى 160
        font_path = os.path.join(current_dir, font_file)
        font_title = ImageFont.truetype(font_path, 240) 
        font_info = ImageFont.truetype(font_path, 160)
        
        w, h = img.size

        # طباعة النصوص مع التوسيط (anchor="mm" تضمن التمركز في المنتصف)
        # العنوان الرئيسي
        draw.text((w/2, h*0.48), fix_ar(t), font=font_title, fill="black", anchor="mm")
        
        # إعداد الطالب
        draw.text((w/2, h*0.72), fix_ar(f"إعداد : {n}"), font=font_info, fill="black", anchor="mm")
        
        # إشراف الأستاذ
        draw.text((w/2, h*0.82), fix_ar(f"إشراف : {s}"), font=font_info, fill="black", anchor="mm")

        result_path = os.path.join(current_dir, "final_design.png")
        img.save(result_path)
        
        with open(result_path, "rb") as f:
            await update.message.reply_photo(f, caption="تم التصميم بنجاح! ✅")
            
    except Exception as e:
        await update.message.reply_text(f"خطأ: {e}")

    return ConversationHandler.END

if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_title)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            SUPER: [MessageHandler(filters.TEXT & ~filters.COMMAND, finish)],
        },
        fallbacks=[]
    )
    app.add_handler(conv)
    print("البوت يعمل الآن... جربه في تليجرام.")
    app.run_polling()