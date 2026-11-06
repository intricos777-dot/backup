# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
import signal
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import click
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text

from polsia.agents.crew_factory import AGENT_MAP, run_agent
from polsia.billing import (
    POLISA_PRICES,
    cancel_subscription,
    create_billing_portal_session,
    create_checkout_session,
    get_price_id,
    list_subscriptions,
)
from polsia.config import (
    CONFIG_DIR,
    CONFIG_FILE,
    DATA_DIR,
    MEMORY_FILE,
    REGISTRY_FILE,
    get_active_business,
    get_business,
    load_config,
    load_registry,
    save_config,
    set_active_business,
)
from polsia.core.llm import LLMInterface
from polsia.core.memory import Memory
from polsia.utils.helpers import format_json, timestamp

console = Console()
DEFAULT_POLL_INTERVAL = 60


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Polsia — AI that builds businesses online."""


@cli.command()
def init():
    """Initialize Polsia with business configuration."""
    cfg = load_config()

    console.print("[bold cyan]Welcome to Polsia![/bold cyan]")
    console.print("Let's set up your business profile.\n")

    cfg["business"]["name"] = Prompt.ask("Business name", default=cfg["business"]["name"])
    cfg["business"]["description"] = Prompt.ask("Business description", default=cfg["business"]["description"])
    cfg["business"]["url"] = Prompt.ask("Website URL", default=cfg["business"]["url"])
    cfg["business"]["target_audience"] = Prompt.ask("Target audience", default=cfg["business"]["target_audience"])

    console.print("\n[bold]LLM Configuration[/bold]")
    cfg["llm"]["provider"] = Prompt.ask("LLM provider", default=cfg["llm"]["provider"])
    cfg["llm"]["model"] = Prompt.ask("Model", default=cfg["llm"]["model"])

    save_config(cfg)
    memory = Memory(MEMORY_FILE)
    memory.set("business_profile", cfg["business"])
    memory.log_event("system", "initialized", {"business": cfg["business"]["name"]})

    console.print("\n[green]✓ Polsia initialized![/green]")
    console.print(f"Config: {CONFIG_FILE}")
    console.print(f"Data: {DATA_DIR}")


@cli.command()
@click.option("--daemon", is_flag=True, help="Run continuously in daemon mode")
@click.option("--interval", default=DEFAULT_POLL_INTERVAL, help="Poll interval in seconds (daemon mode)")
@click.option("--once", is_flag=True, help="Run all agents once and exit")
@click.option("--agent", help="Run a specific agent by name")
@click.option("--business", help="Run agents for a specific registered business (slug)")
def start(daemon, interval, once, agent, business):
    """Start Polsia agents."""
    if business:
        set_active_business(business)
    cfg = load_config(business)
    llm = LLMInterface(
        provider=cfg["llm"]["provider"],
        model=cfg["llm"]["model"],
        api_key=cfg["llm"].get("api_key", ""),
    )
    memory = Memory(MEMORY_FILE)

    business_context = memory.get_business_context()

    if agent:
        if agent not in AGENT_MAP:
            console.print(f"[red]Unknown agent: {agent}. Available: {', '.join(AGENT_MAP.keys())}[/red]")
            return
        agents_to_run = [agent]
    else:
        agents_to_run = list(AGENT_MAP.keys())

    if once or agent:
        _run_selected_agents(agents_to_run, llm, memory, cfg, business_context)
        return

    if daemon:
        _run_daemon(agents_to_run, llm, memory, cfg, interval)
    else:
        _run_selected_agents(agents_to_run, llm, memory, cfg, business_context)


@cli.command()
def status():
    """Show Polsia status and recent activity."""
    memory = Memory(MEMORY_FILE)
    cfg = load_config()

    table = Table(title="Polsia Status")
    table.add_column("Agent", style="cyan")
    table.add_column("Last Run", style="yellow")
    table.add_column("Next Run", style="blue")
    table.add_column("Status", style="green")

    now = datetime.now(timezone.utc)
    for agent_name in AGENT_MAP:
        state = memory.get_agent_state(agent_name)
        last_run_str = state.get("last_run", "never")
        status_text = "idle"
        if last_run_str != "never":
            status_text = "active" if "running" in str(state) else "ready"
        last_display = last_run_str[:19] if last_run_str != "never" else "\u2014"

        acfg = cfg.get("agents", {}).get(agent_name, {})
        interval_min = acfg.get("interval_minutes", 720)
        next_display = "\u2014"
        if last_run_str != "never":
            try:
                last_dt = datetime.fromisoformat(last_run_str)
                last_dt = last_dt.replace(tzinfo=timezone.utc) if last_dt.tzinfo is None else last_dt
                next_dt = last_dt + timedelta(minutes=interval_min)
                if next_dt > now:
                    remaining = int((next_dt - now).total_seconds() / 60)
                    next_display = f"{next_dt.strftime('%H:%M')} ({remaining}m)"
                else:
                    next_display = "due"
            except Exception:
                next_display = "\u2014"

        table.add_row(
            agent_name.replace("_", " ").title(),
            last_display,
            next_display,
            status_text,
        )

    console.print(table)
    console.print(f"\nBusiness: [bold]{cfg['business']['name'] or 'Not configured'}[/bold]")
    reg = cfg["business"].get("registry", {})
    if reg:
        console.print(
            f"  category=[cyan]{reg.get('category', '')}[/cyan] "
            f"lang=[cyan]{reg.get('language', '')}[/cyan] "
            f"path=[cyan]{reg.get('path', '')}[/cyan]"
        )
    console.print(f"Config: {CONFIG_FILE}")
    console.print(f"Memory: {MEMORY_FILE}")

    events = memory.get("events", [])
    if events:
        last = events[-1]
        console.print(f"\nLast event: [{last['timestamp'][:19]}] {last['agent']}: {last['event']}")


@cli.command()
@click.argument("agent_name")
def run(agent_name):
    """Run a single agent by name."""
    cfg = load_config()
    llm = LLMInterface(
        provider=cfg["llm"]["provider"],
        model=cfg["llm"]["model"],
    )
    memory = Memory(MEMORY_FILE)

    if agent_name not in AGENT_MAP:
        console.print(f"[red]Unknown agent: {agent_name}. Available: {', '.join(AGENT_MAP.keys())}[/red]")
        return

    console.print(f"[cyan]Running {agent_name} agent...[/cyan]")
    result = run_agent(agent_name, llm, memory, cfg, context=memory.get_business_context())
    console.print(format_json(result))


@cli.command()
def agents():
    """List all available agents."""
    table = Table(title="Polsia Agents")
    table.add_column("Name", style="cyan")
    table.add_column("Description")

    for name, cls in AGENT_MAP.items():
        agent = cls.__new__(cls)
        table.add_row(name.replace("_", " ").title(), agent.description if hasattr(agent, 'description') else "")

    console.print(table)


@cli.command()
def config():
    """Show current configuration."""
    cfg = load_config()
    console.print(format_json(cfg))


@cli.command()
@click.argument("key")
@click.argument("value")
def set(key, value):
    """Set a config value (dot-separated key)."""
    cfg = load_config()

    parts = key.split(".")
    target = cfg
    for part in parts[:-1]:
        if part not in target:
            target[part] = {}
        target = target[part]

    try:
        value = json.loads(value)
    except (json.JSONDecodeError, ValueError):
        pass

    target[parts[-1]] = value
    save_config(cfg)
    console.print(f"[green]\u2713[/green] Set {key} = {value}")


@cli.command()
def log():
    """Show recent events from memory."""
    memory = Memory(MEMORY_FILE)
    events = memory.get("events", [])
    if not events:
        console.print("No events recorded yet.")
        return

    for event in events[-50:]:
        console.print(f"[dim]{event['timestamp'][:19]}[/dim] [{event['agent']}] {event['event']}")


@cli.command()
@click.argument("query", nargs=-1)
def ask(query):
    """Ask Polsia a question about your business."""
    cfg = load_config()
    llm = LLMInterface(provider=cfg["llm"]["provider"], model=cfg["llm"]["model"])
    memory = Memory(MEMORY_FILE)

    question = " ".join(query)
    context = memory.get_business_context()

    console.print("[cyan]Thinking...[/cyan]")
    response = llm.structured_call(
        system_prompt="You are Polsia, an AI that runs businesses. Answer the user's question based on the business context provided.",
        user_prompt=f"Business Context:\n{context}\n\nQuestion: {question}",
    )

    if "raw" in response:
        console.print(response["raw"])
    else:
        console.print(format_json(response))


# ─── Billing Commands ───────────────────────────────────────────────────────


@cli.group()
def billing():
    """Stripe billing management."""
    pass


@billing.command("plans")
def billing_plans():
    """Show available Polsia plans."""
    table = Table(title="Polsia Pricing Plans")
    table.add_column("Plan", style="cyan")
    table.add_column("Price", style="green")
    table.add_column("Interval", style="yellow")
    table.add_column("Price ID", style="dim")

    for plan, info in POLISA_PRICES.items():
        price_str = f"${info.amount_cents / 100:.0f}"
        if info.interval:
            price_str += f"/{info.interval}"
        table.add_row(plan.replace("_", " ").title(), price_str, info.interval, info.price_id)

    console.print(table)


@billing.command("checkout")
@click.argument("plan")
@click.option("--email", required=True, help="Customer email")
@click.option("--name", help="Customer name")
@click.option("--success-url", help="Override success URL")
@click.option("--cancel-url", help="Override cancel URL")
def billing_checkout(plan, email, name, success_url, cancel_url):
    """Create a Stripe Checkout session for a plan."""
    cfg = load_config()
    price_id = get_price_id(plan)
    if not price_id:
        console.print(f"[red]Unknown plan: {plan}. Run 'polsia billing plans' to see options.[/red]")
        return

    mode = "subscription" if POLISA_PRICES[plan]["type"] == "subscription" else "payment"

    console.print(f"[cyan]Creating {mode} checkout for {plan}...[/cyan]")
    try:
        session = create_checkout_session(
            price_id=price_id,
            customer_email=email,
            customer_name=name,
            mode=mode,
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"polsia_plan": plan, "business": cfg["business"].get("name", "")},
        )
        console.print(f"[green]✓ Checkout session created[/green]")
        console.print(f"Session ID: {session.id}")
        console.print(f"Checkout URL: {session.url}")
        console.print(f"\nSend this URL to the customer:")
        console.print(f"  [bold]{session.url}[/bold]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@billing.command("portal")
@click.option("--customer-id", required=True, help="Stripe Customer ID")
@click.option("--return-url", help="Return URL after portal")
def billing_portal(customer_id, return_url):
    """Create a Stripe Billing Portal session for customer self-service."""
    console.print("[cyan]Creating billing portal session...[/cyan]")
    try:
        session = create_billing_portal_session(customer_id=customer_id, return_url=return_url)
        console.print(f"[green]✓ Portal session created[/green]")
        console.print(f"URL: {session.url}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@billing.command("subscriptions")
def billing_subscriptions():
    """List active subscriptions."""
    console.print("[cyan]Fetching subscriptions...[/cyan]")
    try:
        subs = list_subscriptions(status="active")
        if not subs:
            console.print("[dim]No active subscriptions[/dim]")
            return
        table = Table(title="Active Subscriptions")
        table.add_column("ID", style="cyan")
        table.add_column("Customer", style="yellow")
        table.add_column("Plan", style="green")
        table.add_column("Status", style="blue")
        table.add_column("Current Period End", style="dim")
        for sub in subs:
            plan = sub.get("items", {}).get("data", [{}])[0].get("price", {}).get("nickname", "Unknown")
            table.add_row(
                sub.id,
                sub.customer,
                plan,
                sub.status,
                sub.current_period_end,
            )
        console.print(table)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@billing.command("cancel")
@click.argument("subscription_id")
@click.option("--immediate", is_flag=True, help="Cancel immediately (no proration)")
def billing_cancel(subscription_id, immediate):
    """Cancel a subscription."""
    console.print(f"[cyan]Cancelling subscription {subscription_id}...[/cyan]")
    try:
        result = cancel_subscription(subscription_id, cancel_at_period_end=not immediate)
        console.print(f"[green]✓ Cancelled[/green]")
        console.print(f"Status: {result.status}")
        console.print(f"Cancels at period end: {result.cancel_at_period_end}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@cli.command()
def dashboard():
    """Launch a live-updating dashboard."""
    cfg = load_config()
    llm = LLMInterface(provider=cfg["llm"]["provider"], model=cfg["llm"]["model"])
    memory = Memory(MEMORY_FILE)

    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3),
    )

    with Live(layout, refresh_per_second=1, screen=True) as live:
        try:
            while True:
                header_text = Text(f"Polsia Dashboard \u2014 {cfg['business']['name'] or 'Unconfigured'}", style="bold cyan")
                layout["header"].update(Panel(header_text))

                table = Table(title="Agent Status", box=None)
                table.add_column("Agent", style="cyan", width=22)
                table.add_column("Last Run", style="yellow", width=22)
                table.add_column("Status", style="green", width=12)

                for agent_name in AGENT_MAP:
                    state = memory.get_agent_state(agent_name)
                    last_run = state.get("last_run", "\u2014")
                    if last_run and last_run != "\u2014":
                        last_run = last_run[:19]
                    status = "ready"
                    table.add_row(
                        agent_name.replace("_", " ").title(),
                        last_run,
                        status,
                    )

                layout["body"].update(table)

                events = memory.get("events", [])
                if events:
                    last = events[-1]
                    footer_text = Text(
                        f"[{last['timestamp'][:19]}] {last['agent']}: {last['event']}",
                        style="dim",
                    )
                else:
                    footer_text = Text("No recent events", style="dim")
                layout["footer"].update(Panel(footer_text, title="Activity"))

                import time as t_mod
                t_mod.sleep(2)
        except KeyboardInterrupt:
            live.stop()


def _run_selected_agents(agents, llm, memory, cfg, context):
    for agent_name in agents:
        if not cfg["agents"].get(agent_name, {}).get("enabled", True):
            console.print(f"[dim]Skipping {agent_name} (disabled)[/dim]")
            continue

        console.print(f"[cyan]\u25b6 Running {agent_name} agent...[/cyan]")
        try:
            result = run_agent(agent_name, llm, memory, cfg, context=context)
            console.print(f"[green]\u2713 {agent_name} complete[/green]")
            if "summary" in result:
                console.print(f"  Summary: {result['summary']}")
            elif "next_steps" in result:
                console.print(f"  Next steps: {', '.join(result['next_steps'][:3])}")
        except Exception as e:
            console.print(f"[red]\u2717 {agent_name} failed: {e}[/red]")
            memory.log_event(agent_name, "failed", {"error": str(e)})


def _run_daemon(agents, llm, memory, cfg, interval):
    import time as t_mod
    from datetime import timedelta

    console.print(f"[cyan]Polsia daemon starting \u2014 checking agents every {interval}s[/cyan]")
    console.print("Each agent runs per its interval_minutes setting in config.\n")

    last_runs = {}
    for agent_name in agents:
        state = memory.get_agent_state(agent_name)
        last_run_str = state.get("last_run", "")
        if last_run_str:
            try:
                last_runs[agent_name] = datetime.fromisoformat(last_run_str)
            except Exception:
                last_runs[agent_name] = datetime.min.replace(tzinfo=timezone.utc)

    def handle_signal(sig, frame):
        console.print("\n[yellow]Shutting down Polsia...[/yellow]")
        memory.log_event("system", "shutdown", {})
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    while True:
        now = datetime.now(timezone.utc)
        agents_to_run = []

        for agent_name in agents:
            acfg = cfg.get("agents", {}).get(agent_name, {})
            if not acfg.get("enabled", True):
                continue
            interval_min = acfg.get("interval_minutes", 720)
            last = last_runs.get(agent_name)
            if last is None:
                agents_to_run.append(agent_name)
            elif (now - last).total_seconds() >= interval_min * 60:
                agents_to_run.append(agent_name)

        if agents_to_run:
            context = memory.get_business_context()
            for agent_name in agents_to_run:
                console.print(f"[cyan]\u25b6 Running {agent_name} agent...[/cyan]")
                try:
                    result = run_agent(agent_name, llm, memory, cfg, context=context)
                    console.print(f"[green]\u2713 {agent_name} complete[/green]")
                    if "summary" in result:
                        console.print(f"  Summary: {result['summary']}")
                    elif "next_steps" in result:
                        console.print(f"  Next steps: {', '.join(result['next_steps'][:3])}")
                    last_runs[agent_name] = now
                except Exception as e:
                    console.print(f"[red]\u2717 {agent_name} failed: {e}[/red]")
                    memory.log_event(agent_name, "failed", {"error": str(e)})
            memory.log_event("system", "cycle_complete", {"agents_run": len(agents_to_run)})
        else:
            due_times = {}
            for agent_name in agents:
                acfg = cfg.get("agents", {}).get(agent_name, {})
                if not acfg.get("enabled", True):
                    continue
                interval_min = acfg.get("interval_minutes", 720)
                last = last_runs.get(agent_name)
                if last:
                    elapsed = (now - last).total_seconds()
                    remaining = max(0, int(interval_min * 60 - elapsed))
                    due_times[agent_name] = remaining
            if due_times:
                nearest = min(due_times.values())
                next_agent = min(due_times, key=due_times.get)
                console.print(f"[dim]Next agent ({next_agent}) due in {nearest}s. Ctrl+C to stop.[/dim]")
            else:
                console.print(f"[dim]Waiting... Ctrl+C to stop.[/dim]")

        for _ in range(interval):
            t_mod.sleep(1)


@cli.command()
@click.option("--category", help="Filter businesses by category")
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON")
def businesses(category, as_json):
    """List all registered businesses from the registry."""
    entries = load_registry()
    if not entries:
        console.print("[yellow]No businesses registered. Set POLSIA_REGISTRY to a registry.yaml.[/yellow]")
        return

    if category:
        entries = [e for e in entries if e.get("category") == category]

    if as_json:
        console.print(json.dumps(entries, indent=2))
        return

    console.print(f"[dim]Registry: {REGISTRY_FILE} — {len(entries)} businesses[/dim]\n")
    table = Table(title="Polsia Businesses")
    table.add_column("Business", style="cyan")
    table.add_column("Category", style="green")
    table.add_column("Lang", style="yellow")
    table.add_column("Description")
    for e in entries:
        table.add_row(
            e.get("name", ""),
            e.get("category", ""),
            e.get("language", ""),
            (e.get("description") or "")[:80],
        )
    console.print(table)
    active = get_active_business()
    if active:
        console.print(f"\nActive: [bold]{active}[/bold]")


@cli.command()
@click.argument("slug")
def focus(slug):
    """Set the active business by registry slug."""
    if not get_business(slug):
        console.print(f"[red]Unknown business: {slug}. Use 'polsia businesses' to list them.[/red]")
        return
    set_active_business(slug)
    console.print(f"[green]\u2713 Now focused on: {slug}[/green]")


if __name__ == "__main__":
    cli()
