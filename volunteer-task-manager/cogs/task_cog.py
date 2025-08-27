"""
Discord Cog implementing task management slash commands.

Commands:
 - /task add <details>
 - /task claim <task_id>
 - /task done <task_id>
 - /task unclaim <task_id>
 - /tasks
"""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from db import (
    Task,
    add_task,
    claim_task,
    complete_task,
    get_connection,
    get_task,
    init_db,
    list_tasks,
    unclaim_task,
)


class TaskCog(commands.Cog):
    """Cog containing volunteer task management commands."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Initialize DB connection once per cog
        self.conn = get_connection()
        init_db(self.conn)

    group = app_commands.Group(name="task", description="Manage volunteer tasks")

    @group.command(name="add", description="Add a new volunteer task")
    @app_commands.describe(details="Short description of the task to add")
    async def add(self, interaction: discord.Interaction, details: str):
        """Create a task with status 'active'."""
        task = add_task(self.conn, details)
        await interaction.response.send_message(
            f"Added task #{task.id}: {task.description}", ephemeral=True
        )

    @group.command(name="claim", description="Claim an active task by ID")
    @app_commands.describe(task_id="ID of the task to claim")
    async def claim(self, interaction: discord.Interaction, task_id: int):
        user = interaction.user
        user_name = f"{getattr(user, 'global_name', None) or user.display_name}"
        updated = claim_task(self.conn, task_id, str(user.id), user_name)
        if not updated:
            await interaction.response.send_message(
                "Task not found or already claimed/completed.", ephemeral=True
            )
            return
        await interaction.response.send_message(
            f"You claimed task #{updated.id}: {updated.description}", ephemeral=True
        )

    @group.command(name="done", description="Mark one of your tasks as completed")
    @app_commands.describe(task_id="ID of the task to mark done")
    async def done(self, interaction: discord.Interaction, task_id: int):
        user = interaction.user
        updated = complete_task(self.conn, task_id, str(user.id))
        if not updated:
            await interaction.response.send_message(
                "Task not found, or you are not allowed to complete it.",
                ephemeral=True,
            )
            return
        await interaction.response.send_message(
            f"Marked task #{updated.id} as completed.", ephemeral=True
        )

    @group.command(name="unclaim", description="Release a task you claimed")
    @app_commands.describe(task_id="ID of the task to unclaim")
    async def unclaim(self, interaction: discord.Interaction, task_id: int):
        user = interaction.user
        updated = unclaim_task(self.conn, task_id, str(user.id))
        if not updated:
            await interaction.response.send_message(
                "Task not found, or you are not the claimer.", ephemeral=True
            )
            return
        await interaction.response.send_message(
            f"Unclaimed task #{updated.id}.", ephemeral=True
        )

    @app_commands.command(name="tasks", description="List all volunteer tasks")
    async def tasks(self, interaction: discord.Interaction):
        tasks = list_tasks(self.conn)
        if not tasks:
            await interaction.response.send_message(
                "No tasks yet. Use /task add to create one.", ephemeral=True
            )
            return

        # Build embed with sections
        embed = discord.Embed(
            title="Volunteer Tasks",
            description="Overview of current tasks",
            color=discord.Color.blurple(),
        )

        # Group tasks
        active_lines = []
        claimed_lines = []
        completed_lines = []

        for t in tasks:
            if t.status == "active":
                active_lines.append(f"`#{t.id}` {t.description}")
            elif t.status == "claimed":
                who = t.claimed_by_name or "Unknown"
                claimed_lines.append(f"`#{t.id}` {t.description} — by {who}")
            elif t.status == "completed":
                who = t.claimed_by_name or "Someone"
                when = t.completed_at or ""
                completed_lines.append(
                    f"`#{t.id}` {t.description} — {who} at {when} UTC"
                )

        if active_lines:
            embed.add_field(
                name="🟢 Active",
                value="\n".join(active_lines),
                inline=False,
            )
        if claimed_lines:
            embed.add_field(
                name="🔵 Claimed",
                value="\n".join(claimed_lines),
                inline=False,
            )
        if completed_lines:
            embed.add_field(
                name="✅ Completed",
                value="\n".join(completed_lines),
                inline=False,
            )

        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(TaskCog(bot))

