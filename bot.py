import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import requests

# Load the env variables
load_dotenv()

Bot_token = os.getenv('BOT_TOKEN') # Token of the telegram bot
Bot_username = os.getenv('BOT_USERNAME') # Bot's username on telegram
API_key = os.getenv('API_KEY') # Currency converter API key

# Function that takes an amount to convert and 2 currencies between which the conversion happens
# Returns an amount in desired currency
def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
    url = f"https://api.exchangerate.host/convert?access_key={API_key}&from={from_currency}&to={to_currency}&amount={amount}" # API URL with parameters
    response = requests.get(url) # Send an HTTP request to the API
    data = response.json() # Parse the response as json
    return data['result'] # Return the result

# Same process is repeated for other functions

# Function that takes 2 currencies as an input and returns a current live conversion rate
def currency_rate(start_currency: str, end_currency: str) -> float:
    url = f"https://api.exchangerate.host/live?access_key={API_key}&source={start_currency}&currencies={end_currency}"
    response = requests.get(url)
    data = response.json()
    return data["quotes"][f"{start_currency.upper()}{end_currency.upper()}"]

# Function that takes currenie's code and returns the proper full name of the currency
def currency_name(currency: str) -> str:
    url = f"https://api.exchangerate.host/list?access_key={API_key}"
    response = requests.get(url)
    data = response.json()
    return data["currencies"][currency]

# A starting command that a user enters to initialize the bot
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('I am a currency converter!\nType /help to see what I can do!')

# A help command that tells the user how to interact with the bot
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('You can enter following commands in such format:\n/convert (amount) (start currency) to (end currency) [Example: 100 USD to EUR]\n/rate (start currency) to (end currency) [Example: USD to EUR]\n/name (currency) [Example: USD]')

# The currency_name() command reference in the chat
async def name_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        currency = args[0].upper()

        result = currency_name(currency)
        await update.message.reply_text(result) # Send the result as a message in the chat

    except Exception as e:
        await update.message.reply_text(f"Something went wrong")
        print(e)

# The currency_rate() command reference in the chat
async def rate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        start_currency = args[0].upper()
        end_currency = args[2].upper()

        result = currency_rate(start_currency, end_currency)
        await update.message.reply_text(f"{start_currency.upper()} to {end_currency.upper()} current conversion rate is {result}")

    except Exception as e:
        await update.message.reply_text(f"Something went wrong")
        print(e)

# The convert_currency() command reference in the chat
async def convert_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        args = context.args
        amount = float(args[0])
        from_currency = args[1].upper()
        to_currency = args[3].upper()

        result = convert_currency(amount, from_currency, to_currency)
        await update.message.reply_text(f"{amount} {from_currency} = {result:.2f} {to_currency}")

    except Exception as e:
        await update.message.reply_text(f"Something went wrong")
        print(e)


    if __name__ == '__main__':
        print('starting the bot')
        app = ApplicationBuilder().token(Bot_token).build() # Building the bot

        # Initializing a list of expected commands
        app.add_handler(CommandHandler('start', start_command))
        app.add_handler(CommandHandler('convert', convert_command))
        app.add_handler(CommandHandler('rate', rate_command))
        app.add_handler(CommandHandler('name', name_command))
        app.add_handler(CommandHandler('help', help_command))
    
        print('polling')
        app.run_polling(poll_interval=3) # Polling the bot
