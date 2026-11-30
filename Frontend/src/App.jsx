import { useState, useEffect } from 'react'
import './App.css'

const testBackend = async () => {
  const response = await fetch("http://127.0.0.1:8000/");
  const data = await response.json();

  alert(data.message);
};

function App() {
  const [darkMode, setDarkMode] = useState(false)

  const [transactions, setTransactions] = useState([])

  const [inventory, setInventory] = useState([])

  const [sales, setSales] = useState(null)

  useEffect(() => {
  fetch("http://127.0.0.1:8000/transactions")
    .then(response => response.json())
    .then(data => {
      setTransactions(data.transactions)
      console.log("Transactions:", data)
    })
    .catch(error => {
      console.error("Failed to fetch transactions:", error)
    })
}, [])

useEffect(() => {
  fetch("http://127.0.0.1:8000/inventory")
    .then(response => response.json())
    .then(data => {
      setInventory(data.inventory)
      console.log("Inventory:", data)
    })
    .catch(error => {
      console.error("Failed to fetch inventory:", error)
    })
}, [])

useEffect(() => {
  fetch("http://127.0.0.1:8000/sales/today")
    .then(response => response.json())
    .then(data => {
      setSales(data)
      console.log("Sales:", data)
    })
    .catch(error => {
      console.error("Failed to fetch sales:", error)
    })
}, [])

  const [transcript, setTranscript] = useState("")
  const [isListening, setIsListening] = useState(false)

  const [karoResponse, setKaroResponse] = useState("")

  const startListening = () => {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition

  if (!SpeechRecognition) {
    alert("Speech recognition is not supported in this browser.")
    return
  }

  const recognition = new SpeechRecognition()

  recognition.lang = "en-IN"
  recognition.continuous = false
  recognition.interimResults = false

  setIsListening(true)
  setTranscript("")

  recognition.onstart = () => {
    console.log("KARO listening...")
  }

  recognition.onresult = async (event) => {
    const command = event.results[0][0].transcript

    console.log("KARO heard:", command)
    setTranscript(command)

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/commands/ai?command=${encodeURIComponent(command)}`,
        {
          method: "POST"
        }
      )

      const data = await response.json()

      console.log("KARO AI Response:", data)
      setKaroResponse(data)

    } catch (error) {
      console.error("KARO AI Error:", error)
      alert("Could not connect to KARO backend")
    }
  }

  recognition.onerror = (event) => {
    console.error("Speech recognition error:", event.error)
    setIsListening(false)

    if (event.error === "not-allowed") {
      alert("Please allow microphone access for KARO.")
    }
  }

  recognition.onend = () => {
    console.log("KARO stopped listening")
    setIsListening(false)
  }

  try {
  recognition.start()
} catch (error) {
  console.error("Could not start speech recognition:", error)
  setIsListening(false)
  alert("KARO could not access the microphone. Please allow microphone access for this site.")
}
}
  
  return (
    <div className={darkMode ? 'app dark' : 'app'}>

      {/* NAVBAR */}
      <nav className="navbar">
        <div className="brand">
          <div className="brand-mark">K</div>
          <span>KARO</span>
        </div>

        <div className="nav-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
          <a href="#records">Records</a>
          <a href="#business">For businesses</a>
        </div>

        <div className="nav-actions">
          <button
            className="theme-toggle"
            onClick={() => setDarkMode(!darkMode)}
          >
            {darkMode ? '☀️' : '🌙'}
          </button>

          <button className="nav-button">
            Try KARO
          </button>
        </div>
      </nav>


      {/* HERO */}
      <main>

        <section className="hero">

          <div className="hero-badge">
            <span className="status-dot"></span>
            VOICE-FIRST AI FOR EVERYDAY BUSINESS
          </div>

          <h1>
            Your business.
            <br />
            <span>Your voice.</span>
          </h1>

          <p className="hero-text">
            KARO turns natural voice commands into real business actions.
            Track payments, manage customers, record sales and more —
            without navigating complicated software.
          </p>

          <div className="voice-demo">

            <div className="voice-icon">
              🎙️
            </div>

            <div className="voice-content">
              <span className="voice-label">
                TRY SAYING
              </span>

              <p>
                "Ramesh ne ₹2,000 udhaar liya."
              </p>
            </div>

            <button className="play-button">
              ▶
            </button>

          </div>

          <div className="hero-actions">
            <button className="primary-button" onClick={startListening}>
  <span>🎙️</span>
  {isListening ? "Listening..." : "Talk to KARO"}
</button>

            <button className="secondary-button">
              See how it works →
            </button>
          </div>

          <p className="hero-note">
            Speak naturally in Hindi, English or Hinglish.
          </p>
                    {transcript && (
            <div className="voice-transcript">
              <span>YOU SAID</span>
              <p>"{transcript}"</p>
            </div>
          )}

          {karoResponse && (
            <div className="karo-response">
              <span>KARO</span>

              <p>
                {karoResponse.message}
              </p>

              {karoResponse.customer && (
                <p>
                  <strong>Customer:</strong> {karoResponse.customer}
                </p>
              )}

              {karoResponse.amount !== undefined && (
                <p>
                  <strong>Amount:</strong> ₹{karoResponse.amount}
                </p>
              )}

              {karoResponse.outstanding !== undefined && (
                <p>
                  <strong>Outstanding:</strong> ₹{karoResponse.outstanding}
                </p>
              )}
               <button
      className="karo-ok-button"
      onClick={() => setKaroResponse("")}
    >
      OK
    </button>
            </div>
          )}

        </section>


        {/* VISUAL / PRODUCT PREVIEW */}
        <section className="product-preview">

          <div className="preview-glow"></div>

          <div className="dashboard">

            <div className="dashboard-top">
              <div>
                <span className="small-label">
                  KARO WORKSPACE
                </span>

                <h2>
                  Good morning 👋
                </h2>

                <p>
                  Here's what's happening with your business.
                </p>
              </div>

              <div className="mini-avatar">
                K
              </div>
            </div>


            <div className="stats">

              <div className="stat-card">
                <span>Today's Sales</span>
                <strong>₹12,450</strong>
                <small>↑ 12.4% today</small>
              </div>

              <div className="stat-card">
                <span>Pending Payments</span>
                <strong>₹4,200</strong>
                <small>8 customers</small>
              </div>

              <div className="stat-card">
                <span>Customers</span>
                <strong>128</strong>
                <small>+6 this month</small>
              </div>

            </div>


            <div className="workspace">

              <div className="activity">

                <div className="section-heading">
                  <div>
                    <span className="small-label">
                      RECENT ACTIVITY
                    </span>

                    <h3>
                      What KARO did
                    </h3>
                  </div>

                  <span className="live">
                    ● Live
                  </span>
                </div>


                <div className="activity-item">
                  <div className="activity-icon">
                    ₹
                  </div>

                  <div>
                    <strong>
                      Credit added for Ramesh
                    </strong>

                    <p>
                      ₹2,000 · Just now
                    </p>
                  </div>

                  <span className="success">
                    Done
                  </span>
                </div>


                <div className="activity-item">
                  <div className="activity-icon">
                    ✓
                  </div>

                  <div>
                    <strong>
                      Payment received
                    </strong>

                    <p>
                      Sharma · ₹500 · 12 min ago
                    </p>
                  </div>

                  <span className="success">
                    Done
                  </span>
                </div>

              </div>


              <div className="ask-karo">

                <span className="small-label">
                  ASK KARO
                </span>

                <div className="ask-box">

                  <div className="mic-circle">
                    🎙️
                  </div>

                  <div>
                    <p>
                      "Ramesh ka kitna payment baaki hai?"
                    </p>

                    <span>
                      Ask anything about your business
                    </span>
                  </div>

                </div>

                <button className="ask-button">
                  Ask KARO
                </button>

              </div>

            </div>

          </div>
        </section>



                {/* RECORDS */}
        <section id="records" className="records-section">

          <div className="section-intro">
            <span className="eyebrow">
              BUSINESS RECORDS
            </span>

            <h2>
              Everything your business
              <span> needs to track.</span>
            </h2>

            <p>
              View your transactions, inventory and sales in one place.
            </p>
          </div>

          <div className="records-grid">

            <div className="record-card">
              <div className="record-header">
                <div>
                  <span className="small-label">
                    TRANSACTIONS
                  </span>

                  <h3>
                    Recent transactions
                  </h3>
                </div>

                <div className="record-icon">
                  ₹
                </div>
              </div>

              <div className="record-list">

  {transactions.slice(0, 5).map((transaction) => (
    <div className="record-item" key={transaction.id}>

      <div>
        <strong>{transaction.customer}</strong>

        <p>
          {transaction.type}
        </p>
      </div>

      <span
        className={
          transaction.type === "Credit"
            ? "record-credit"
            : "record-payment"
        }
      >
        {transaction.type === "Credit" ? "+" : "-"}
        ₹{transaction.amount}
      </span>

    </div>
  ))}

</div>
            </div>


            <div className="record-card">

              <div className="record-header">
                <div>
                  <span className="small-label">
                    INVENTORY
                  </span>

                  <h3>
                    Current stock
                  </h3>
                </div>

                <div className="record-icon">
                  +
                </div>
              </div>

              <div className="record-list">

  {inventory.slice(0, 5).map((item) => (
    <div className="record-item" key={item.id}>

      <div>
        <strong>{item.item}</strong>

        <p>
          Stock available
        </p>
      </div>

      <span>
        {item.quantity} units
      </span>

    </div>
  ))}

</div>

            </div>


            <div className="record-card">

              <div className="record-header">
                <div>
                  <span className="small-label">
                    SALES
                  </span>

                  <h3>
                    Recent sales
                  </h3>
                </div>

                <div className="record-icon">
                  ↗
                </div>
              </div>

              <div className="record-list">

                <div className="record-item">
                  <div>
                    <strong>Today's sales</strong>
                    <p>Sales recorded</p>
                  </div>

                  <span>
  ₹{sales ? sales.total_sales : 0}
</span>
                </div>

                <div className="record-item">
                  <div>
                    <strong>Transactions</strong>
                    <p>Today's count</p>
                  </div>

                  <span>
  {sales ? sales.number_of_sales : 0}
</span>
                </div>

              </div>

            </div>

          </div>

        </section>


        {/* FEATURES */}
        <section id="features" className="features-section">

          <div className="section-intro">
            <span className="eyebrow">
              ONE VOICE. MANY ACTIONS.
            </span>

            <h2>
              Let KARO handle the
              <span> busywork.</span>
            </h2>

            <p>
              You speak naturally. KARO understands the intent,
              takes the action and gives you the result.
            </p>
          </div>


          <div className="feature-grid">

            <div className="feature-card large">
              <div className="feature-number">
                01
              </div>

              <div className="feature-symbol">
                ₹
              </div>

              <h3>
                Track payments
              </h3>

              <p>
                Record credits, payments and outstanding balances
                without manually updating a ledger.
              </p>

              <div className="example">
                “Ramesh ne ₹500 de diye.”
              </div>
            </div>


            <div className="feature-card">
              <div className="feature-number">
                02
              </div>

              <div className="feature-symbol">
                ◉
              </div>

              <h3>
                Manage customers
              </h3>

              <p>
                Find customer balances and transaction history
                just by asking.
              </p>

              <div className="example">
                “Ramesh ka kitna baaki hai?”
              </div>
            </div>


            <div className="feature-card">
              <div className="feature-number">
                03
              </div>

              <div className="feature-symbol">
                ↗
              </div>

              <h3>
                Ask about sales
              </h3>

              <p>
                Get quick answers about your daily business
                without digging through records.
              </p>

              <div className="example">
                “Aaj meri sales kitni hui?”
              </div>
            </div>


            <div className="feature-card">
              <div className="feature-number">
                04
              </div>

              <div className="feature-symbol">
                +
              </div>

              <h3>
                Record inventory
              </h3>

              <p>
                Update stock and record incoming items using
                simple voice commands.
              </p>

              <div className="example">
                “20 Maggi ka stock aaya.”
              </div>
            </div>

          </div>
        </section>


        {/* HOW IT WORKS */}
        <section id="how-it-works" className="how-section">

          <div className="section-intro center">

            <span className="eyebrow">
              HOW KARO WORKS
            </span>

            <h2>
              From <span>voice</span> to action.
            </h2>

            <p>
              No forms. No complicated menus. Just tell KARO
              what needs to be done.
            </p>

          </div>


          <div className="steps">

            <div className="step">
              <div className="step-circle">
                01
              </div>

              <h3>
                Speak naturally
              </h3>

              <p>
                Tell KARO what happened or what you need,
                just like talking to another person.
              </p>
            </div>


            <div className="step-line"></div>


            <div className="step">
              <div className="step-circle">
                02
              </div>

              <h3>
                KARO understands
              </h3>

              <p>
                AI identifies the intent, important details
                and the action that needs to happen.
              </p>
            </div>


            <div className="step-line"></div>


            <div className="step">
              <div className="step-circle">
                03
              </div>

              <h3>
                Action happens
              </h3>

              <p>
                KARO updates your business records and
                gives you a clear confirmation.
              </p>
            </div>

          </div>
        </section>


        {/* CTA */}
        <section id="business" className="cta-section">

          <div className="cta-inner">

            <span className="eyebrow">
              MEET KARO
            </span>

            <h2>
              Your business,
              <br />
              <span>just one voice away.</span>
            </h2>

            <p>
              Stop operating software.
              Start telling it what to do.
            </p>

            <button className="primary-button">
              🎙️ Start with KARO
            </button>

          </div>

        </section>

      </main>


      {/* FOOTER */}
      <footer className="footer">

        <div className="brand">
          <div className="brand-mark">
            K
          </div>

          <span>
            KARO
          </span>
        </div>

        <p>
          Bas bolo. KARO kar dega.
        </p>

        <span className="copyright">
          © 2026 KARO
        </span>

      </footer>

    </div>
  )
}

export default App