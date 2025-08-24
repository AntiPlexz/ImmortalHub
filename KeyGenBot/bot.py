import os
import asyncio
import logging
import discord
from discord.ext import commands
from key_manager import KeyManager

# Configure Discord bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Initialize key manager
key_manager = KeyManager()

@bot.event
async def on_ready():
    """Event triggered when bot is ready"""
    logging.info(f'{bot.user} has logged in to Discord!')
    logging.info(f'Bot is in {len(bot.guilds)} guilds')

@bot.event
async def on_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ Command not found. Use `!help` to see available commands.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing required argument: {error.param}")
    else:
        logging.error(f"Command error: {error}")
        await ctx.send("❌ An error occurred while processing your command.")

@bot.command(name='genkey')
async def generate_key(ctx):
    """Generate a new key for the user"""
    try:
        user_id = str(ctx.author.id)
        username = str(ctx.author)
        
        # Check if user already has an active key
        existing_key = key_manager.get_user_active_key(user_id)
        if existing_key:
            embed = discord.Embed(
                title="🔑 Existing Key Found",
                description=f"You already have an active key: `{existing_key['key']}`",
                color=discord.Color.orange()
            )
            embed.add_field(name="Created", value=existing_key['created_at'][:19], inline=True)
            embed.add_field(name="Uses", value=existing_key['uses_count'], inline=True)
            await ctx.send(embed=embed)
            return
        
        # Generate new key
        new_key = key_manager.generate_key(user_id, username)
        
        embed = discord.Embed(
            title="🔑 New Key Generated",
            description=f"Your new key: `{new_key['key']}`",
            color=discord.Color.green()
        )
        embed.add_field(name="User", value=username, inline=True)
        embed.add_field(name="Created", value=new_key['created_at'][:19], inline=True)
        embed.set_footer(text="Keep your key secure! Use it in your Roblox scripts.")
        
        # Send via DM if possible
        try:
            await ctx.author.send(embed=embed)
            await ctx.send("✅ Key sent to your DMs!")
        except discord.Forbidden:
            await ctx.send(embed=embed)
            
        logging.info(f"Generated key for user {username} ({user_id})")
        
    except Exception as e:
        logging.error(f"Error generating key: {e}")
        await ctx.send("❌ Failed to generate key. Please try again later.")

@bot.command(name='mykey')
async def my_key(ctx):
    """Show user's current active key"""
    try:
        user_id = str(ctx.author.id)
        username = str(ctx.author)
        
        key_data = key_manager.get_user_active_key(user_id)
        
        if not key_data:
            embed = discord.Embed(
                title="❌ No Active Key",
                description="You don't have an active key. Use `!genkey` to generate one.",
                color=discord.Color.red()
            )
        else:
            embed = discord.Embed(
                title="🔑 Your Active Key",
                description=f"Key: `{key_data['key']}`",
                color=discord.Color.blue()
            )
            embed.add_field(name="Created", value=key_data['created_at'][:19], inline=True)
            embed.add_field(name="Uses", value=key_data['uses_count'], inline=True)
            embed.add_field(name="Status", value="✅ Active" if key_data['is_active'] else "❌ Inactive", inline=True)
        
        # Send via DM if possible
        try:
            await ctx.author.send(embed=embed)
            await ctx.send("✅ Key info sent to your DMs!")
        except discord.Forbidden:
            await ctx.send(embed=embed)
            
    except Exception as e:
        logging.error(f"Error getting user key: {e}")
        await ctx.send("❌ Failed to retrieve key information.")

@bot.command(name='revokekey')
async def revoke_key(ctx):
    """Revoke user's active key"""
    try:
        user_id = str(ctx.author.id)
        username = str(ctx.author)
        
        result = key_manager.revoke_user_key(user_id)
        
        if result:
            embed = discord.Embed(
                title="🔒 Key Revoked",
                description="Your key has been successfully revoked.",
                color=discord.Color.red()
            )
            embed.set_footer(text="Use !genkey to generate a new key.")
            logging.info(f"Revoked key for user {username} ({user_id})")
        else:
            embed = discord.Embed(
                title="❌ No Active Key",
                description="You don't have an active key to revoke.",
                color=discord.Color.orange()
            )
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        logging.error(f"Error revoking key: {e}")
        await ctx.send("❌ Failed to revoke key.")

@bot.command(name='keystats')
async def key_stats(ctx):
    """Show key system statistics (admin only)"""
    try:
        # Simple admin check - you can modify this based on your needs
        if ctx.author.guild_permissions.administrator:
            stats = key_manager.get_system_stats()
            
            embed = discord.Embed(
                title="📊 Key System Statistics",
                color=discord.Color.purple()
            )
            embed.add_field(name="Total Keys", value=stats['total_keys'], inline=True)
            embed.add_field(name="Active Keys", value=stats['active_keys'], inline=True)
            embed.add_field(name="Total Uses", value=stats['total_uses'], inline=True)
            
            await ctx.send(embed=embed)
        else:
            await ctx.send("❌ You need administrator permissions to use this command.")
            
    except Exception as e:
        logging.error(f"Error getting key stats: {e}")
        await ctx.send("❌ Failed to retrieve statistics.")

def run_discord_bot():
    """Run the Discord bot"""
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        logging.error("DISCORD_BOT_TOKEN environment variable not set!")
        return
    
    try:
        bot.run(token)
    except Exception as e:
        logging.error(f"Failed to run Discord bot: {e}")
