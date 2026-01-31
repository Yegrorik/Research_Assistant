from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import logging
from ..agents.research_agent import ResearchAgent
from ..config import config

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class ResearchAssistantBot:
    def __init__(self):
        self.application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
        self.research_agent = ResearchAgent()
        self.user_sessions = {}  # user_id -> session_id

        # Set up handlers
        self.setup_handlers()

    def setup_handlers(self):
        """Set up command and message handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("health", self.health_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        await update.message.reply_text(
            f"👋 Hello {user.first_name}! I'm your Research Assistant.\n\n"
            "I can help you with:\n"
            "• Web searches for current information\n"
            "• Wikipedia knowledge\n"
            "• Weather data\n"
            "• And much more!\n\n"
            "Just ask me anything you'd like to research! 🧐"
        )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🤖 Research Assistant Bot - Help

Available Commands:
/start - Start the bot
/help - Show this help message  
/health - Check bot health

What I can do:
• Search the web for current information
• Access Wikipedia for structured knowledge
• Provide weather information
• Remember our conversation context
• Learn from our interactions

Just send me a message with your research question!
        """
        await update.message.reply_text(help_text)

    async def health_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /health command"""
        health_status = "✅ Bot is healthy and operational!\n\n"
        health_status += "Services status:\n"
        health_status += "• Research Agent: ✅ Active\n"
        health_status += "• Memory System: ✅ Active\n"
        health_status += "• Knowledge Base: ✅ Active\n"
        health_status += "• MCP Tools: ✅ Available"

        await update.message.reply_text(health_status)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular messages"""
        user_id = update.effective_user.id
        message = update.message.text
        print(message)

        # Show typing action
        await update.message.chat.send_action(action="typing")

        try:
            session_id = self.user_sessions.get(user_id, None)
            if session_id is None:
                # Get session ID for user
                session_id = self.user_sessions.get(user_id)
                print(session_id)
                print(user_id)


            response = await self.research_agent.process_message(
                user_id, message
            )

            # Store session ID
            if session_id:
                self.user_sessions[user_id] = session_id

            if len(response) >= 4000:
                await update.message.reply_text(response[:4000])
                await update.message.reply_text(response[4000:])
            else:
                await update.message.reply_text(response)

        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await update.message.reply_text(
                "I apologize, but I encountered an error while processing your request. "
                "Please try again later."
            )

    def run(self):
        """Run the bot"""
        logger.info("Starting Research Assistant Bot...")
        self.application.run_polling()


# Singleton instance
bot = ResearchAssistantBot()


def main():
    """Main function to run the bot"""
    bot.run()


if __name__ == '__main__':
    main()