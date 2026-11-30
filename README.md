# KARO — The Voice Operator for Small Businesses

> **Bas bolo. KARO kar dega.**

KARO is a voice-first AI operator built for India's small businesses.

Instead of making shopkeepers navigate menus, forms, and accounting screens, KARO lets them simply speak natural commands. KARO understands the command, extracts the required information, executes the appropriate business action, and updates the records.

## The Problem

Small business owners often manage:

- Customer credit and payments
- Outstanding balances
- Inventory
- Daily sales
- Business records

Traditional software requires them to manually enter and navigate this information.

For many shopkeepers, **speaking is easier than operating complex software.**

## Our Solution

KARO turns natural voice commands into real business actions.

For example:

> "Ramesh ne 2000 rupaye udhaar liye."

KARO understands this as a credit transaction and records it for Ramesh.

Other examples:

> "Ramesh ne 500 rupaye de diye."

> "Ramesh ka kitna baaki hai?"

> "Aaj 20 Maggi aayi."

> "Aaj meri total sales kitni hui?"

## Key Features

- 🎙️ Voice-first interaction
- 🤖 AI-powered command understanding
- 💰 Customer credit and payment tracking
- 📊 Outstanding balance queries
- 📦 Inventory tracking
- 🧾 Transaction history
- 📈 Daily sales information
- ⚡ Real-time updates in the dashboard
- 🐳 Docker Compose setup for easy deployment

## How It Works

```text
Voice Input
     ↓
Speech Recognition
     ↓
KARO AI Agent
     ↓
Intent + Entity Extraction
     ↓
Backend Validation
     ↓
Business Action
     ↓
SQLite Database
     ↓
Updated Records / Response