from telethon import TelegramClient, events
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
import asyncio
import config

client = TelegramClient('sessions\\main', config.api_id, config.api_hash)
bot = Bot(token=config.bot_token)

async def send_to_bot(message_text: str, reply_markup=None):
    try:
        await bot.send_message(
            chat_id=config.user_id,
            text=message_text,
            parse_mode='HTML',
            reply_markup=reply_markup,
            disable_web_page_preview=False
        )
    except Exception as e:
        print('[x] Bot error: ', e)


@client.on(events.NewMessage(chats=config.channel_username))
async def handler(event):
    message = event.message.message
    arraymsg = message.split('\n')

    try:
        collection = arraymsg[0].replace('➔', '').replace('offer', '').strip()
        name = arraymsg[2].replace(' - Name: ', '').split('#')[0].strip()
        number = int(arraymsg[2].split('#')[1].split(' (supply ')[0].strip())
        priceTON = float(arraymsg[3].replace(' - Cost: ', '').split('TON')[0].strip())
        priceUSD = float(arraymsg[3].split(' TON ($')[1].replace(')', '').strip())

        if priceTON < config.max_ton_price and name == config.sticker_name:
            buy_url = None
            if event.message.reply_markup and event.message.reply_markup.rows:
                for row in event.message.reply_markup.rows:
                    for button in row.buttons:
                        if hasattr(button, 'url'):
                            buy_url = button.url
                            break

            preview_url = None
            if getattr(event.message.media, 'webpage', None):
                preview_url = event.message.media.webpage.url

            caption = f' {collection}: {name} #{number}\n - {priceTON} TON (${priceUSD})'
            log = caption

            if preview_url:
                caption += f' <a href="{preview_url}">\u2063</a>'

            keyboard = [[InlineKeyboardButton('🤑 Buy on Palace', url=buy_url)]] if buy_url else None
            markup = InlineKeyboardMarkup(keyboard) if keyboard else None

            print('\n' + log + '\n')
            await send_to_bot(caption, markup)

    except Exception as e:
        print('[x] Parsing error: ', e)


async def main():
    while True:
        try:
            await client.start()
            print('[+] Waiting for offers...')
            await client.run_until_disconnected()
        except Exception as e:
            print('[x] Error: ', e)
            await asyncio.sleep(3)

if __name__ == '__main__':
    asyncio.run(main())
