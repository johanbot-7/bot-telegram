from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters, CallbackQueryHandler
)
import random
from datetime import datetime

TOKEN = "8527070285:AAGsLZy6Gff0IYbXLLpvAFM-6P-S0Jki_nc"

USUARIOS_PERMITIDOS = {7957443258, 7811608909, 1373109233}
ADMIN_ID = 7957443258
GRUPO_LOGS = - 1003827087347
# ================= CUENTAS =================

CUENTAS = [
    {"correo": "cuenta1@mail.com", "pass": "123"},
    {"correo": "cuenta2@mail.com", "pass": "456"},
]

cuentas_disponibles = CUENTAS.copy()

# ================= COLORES =================

COLORES = ["Rojo","Azul","Negro","Blanco","Dorado","Verde","Rosa","Morado"]

# ================= MENU =================

MENU = """━━━━━━━━━━━━━
OPCIONES DISPONIBLES🎮

1. Cromar calipers
2. Cromar luces
3. Ventanas GG
4. Modificar 1 HP
5. Cromar rines
6. Cromar aleron
7. Traspasar auto
8. Modificar shiftime
9. Quitar parachoques
10. Auto 6 segundos
11. Modificar ID
12. 30k / 50M
13. Comprar casas
14. Cuenta full
15. Auto Full GG
16. Cuentas respaldo
━━━━━━━━━━━━━
Escribe el número:
"""

# ================= UTILS =================

async def verificar_usuario(update):
    return update.effective_user.id in USUARIOS_PERMITIDOS

async def enviar_admin(context, user, respuestas):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    tipo = "Privado" if not user.username else "Público"

    texto = f"""📥 NUEVA SOLICITUD

👤 Nombre: {user.first_name}
🆔 ID: {user.id}
🔗 Usuario: @{user.username}
🔒 Tipo: {tipo}
📅 Fecha: {fecha}

📋 Datos:
{respuestas}
"""

    fotos = await context.bot.get_user_profile_photos(user.id)

    if fotos.total_count > 0:
        await context.bot.send_photo(
            ADMIN_ID,
            fotos.photos[0][-1].file_id,
            caption=texto
        )
    else:
        await context.bot.send_message(ADMIN_ID, texto)

# ================= START =================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await verificar_usuario(update):
        await update.message.reply_text("❌ Sin acceso")
        return

    context.user_data.clear()
    await update.message.reply_text(MENU)
    await update.message.reply_text("Elige una función respondiendo con el número correspondiente:")
# ================= OPCIONES =================

async def manejar_opcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    user = update.effective_user

    if texto not in [str(i) for i in range(1, 17)]:
        return

    context.user_data.clear()
    context.user_data["opcion"] = texto
    context.user_data["respuestas"] = []

    # OPCIONES CON FORMULARIO
    if texto in ["1","2","3","5","6","15"]:
        context.user_data["preguntas"] = ["Correo:", "Contraseña:", "Modelo del auto:"]
        context.user_data["paso"] = 0

        await update.message.reply_text("📧 Correo:")
        return

    # OPCION 16
    if texto == "16":
        await enviar_cuenta(update, context)
        return

    # OPCIONES SIN PREGUNTAS
    context.user_data["respuestas"].append(f"Opción: {texto}")
    await finalizar(update, context)

# ================= RESPUESTAS =================

async def manejar_respuestas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    respuestas = context.user_data["respuestas"]
    paso = context.user_data["paso"]
    preguntas = context.user_data["preguntas"]

    respuestas.append(update.message.text)
    paso += 1

    if paso < len(preguntas):
        context.user_data["paso"] = paso
        await update.message.reply_text(preguntas[paso])
    else:
        botones = [
            [InlineKeyboardButton(c, callback_data=f"color_{c}")]
            for c in COLORES
        ]

        await update.message.reply_text(
            "🎨 Selecciona un color:",
            reply_markup=InlineKeyboardMarkup(botones)
        )

# ================= BOTONES =================

async def botones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = query.from_user

    # ===== COLOR =====
    if query.data.startswith("color_"):
        color = query.data.split("_")[1]

        context.user_data["respuestas"].append(f"Color: {color}")

        await query.edit_message_text(f"✅ Color seleccionado: {color}")

        respuestas = "\n".join(context.user_data["respuestas"])
        await enviar_admin(context, user, respuestas)

        await context.bot.send_message(
            chat_id=user.id,
            text="✅ Solicitud enviada\n\n" + MENU
        )

        context.user_data.clear()
        return

    # ===== CUENTAS =====
    cuenta = context.user_data.get("cuenta")

    if query.data == "ok":
        if cuenta in cuentas_disponibles:
            cuentas_disponibles.remove(cuenta)

        context.user_data["respuestas"].append(
            f"Cuenta: {cuenta['correo']} / {cuenta['pass']}"
        )

        await query.edit_message_text("✅ Cuenta aceptada")

        respuestas = "\n".join(context.user_data["respuestas"])
        await enviar_admin(context, user, respuestas)

        await context.bot.send_message(user.id, "✅ Terminado\n\n" + MENU)

        context.user_data.clear()

    elif query.data == "no":
        await enviar_cuenta(query, context)

# ================= CUENTAS =================

async def enviar_cuenta(update, context):
    if not cuentas_disponibles:
        await update.message.reply_text("❌ Sin cuentas")
        return

    cuenta = random.choice(cuentas_disponibles)
    context.user_data["cuenta"] = cuenta
    context.user_data["respuestas"] = []

    botones = [[
        InlineKeyboardButton("Aceptar", callback_data="ok"),
        InlineKeyboardButton("Rechazar", callback_data="no")
    ]]

    texto = f"🎁 CUENTA\n📧 {cuenta['correo']}\n🔐 {cuenta['pass']}"

    await update.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(botones))

# ================= FINAL =================

async def finalizar(update, context):
    user = update.effective_user
    respuestas = "\n".join(context.user_data["respuestas"])

    await enviar_admin(context, user, respuestas)

    await context.bot.send_message(user.id, "✅ Terminado\n\n" + MENU)

    context.user_data.clear()

# ================= ROUTER =================

async def router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await verificar_usuario(update):
        return

    if "preguntas" in context.user_data:
        await manejar_respuestas(update, context)
    else:
        await manejar_opcion(update, context)

# ================= ADMIN =================

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    texto = " ".join(context.args)

    for user_id in USUARIOS_PERMITIDOS:
        try:
            await context.bot.send_message(user_id, texto)
        except:
            pass

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global cuentas_disponibles
    cuentas_disponibles = CUENTAS.copy()
    await update.message.reply_text("🔄 Reset hecho")

# ================= MAIN =================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(CommandHandler("reset", reset))

app.add_handler(CallbackQueryHandler(botones))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, router))

print("BOT FUNCIONANDO 🔥")
app.run_polling()