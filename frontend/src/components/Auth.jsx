
import { useState } from 'react'

const API_URL = 'http://localhost:5001'

function Auth({ onLogin, initialMode = 'login', onClose }) {
    const [mode, setMode] = useState(initialMode)
    const [name, setName] = useState('')
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e) => {
        e.preventDefault()

        if (loading) return

        setError('')
        setLoading(true)

        try {
            const response = await fetch(
                `${API_URL}/api/${mode === 'signup' ? 'signup' : 'login'}`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        ...(mode === 'signup' && {
                            name: name.trim()
                        }),
                        email: email.trim().toLowerCase(),
                        password
                    })
                }
            )

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.error || 'Authentication failed.')
            }

            if (!data.token || !data.user) {
                throw new Error('Invalid server response. Please try again.')
            }

            onLogin(data.token, data.user)

        } catch (err) {
            setError(
                err.message === 'Failed to fetch'
                    ? 'Unable to connect to server. Please check your backend.'
                    : err.message
            )
        } finally {
            setLoading(false)
        }
    }

    const switchMode = () => {
        setMode(mode === 'login' ? 'signup' : 'login')
        setError('')
        setPassword('')
    }

    return (
        <section className="auth-page">
            <div className="auth-card">
                <button
                    type="button"
                    onClick={onClose}
                    className="auth-close-button"
                >
                    ✕ Back to Home
                </button>
                <div className="auth-brand">
                    <span>◎</span>
                    <h1>Inner<span>Lens</span></h1>
                    <p>See Beyond Expressions</p>
                </div>

                <div className="auth-heading">
                    <span className="eyebrow">YOUR WELL-BEING SPACE</span>

                    <h2>
                        {mode === 'login'
                            ? 'Welcome back.'
                            : 'Begin your journey.'}
                    </h2>

                    <p>
                        {mode === 'login'
                            ? 'Sign in to continue your journey.'
                            : 'Create an account to get started.'}
                    </p>
                </div>

                <form onSubmit={handleSubmit}>

                    {mode === 'signup' && (
                        <label>
                            Full Name

                            <input
                                type="text"
                                placeholder="Enter your name"
                                value={name}
                                onChange={e => setName(e.target.value)}
                                required
                                maxLength={100}
                                autoComplete="name"
                            />
                        </label>
                    )}

                    <label>
                        Email Address

                        <input
                            type="email"
                            placeholder="Enter your email"
                            value={email}
                            onChange={e => setEmail(e.target.value)}
                            required
                            autoComplete="email"
                        />
                    </label>

                    <label>
                        Password

                        <input
                            type="password"
                            placeholder="Minimum 8 characters"
                            value={password}
                            onChange={e => setPassword(e.target.value)}
                            required
                            minLength={8}
                            autoComplete={
                                mode === 'login'
                                    ? 'current-password'
                                    : 'new-password'
                            }
                        />
                    </label>

                    {error && (
                        <p className="auth-error" role="alert">
                            {error}
                        </p>
                    )}

                    <button type="submit" disabled={loading}>
                        {loading
                            ? 'Please wait...'
                            : mode === 'login'
                                ? 'Login →'
                                : 'Create Account →'}
                    </button>

                </form>

                <div className="auth-switch">
                    {mode === 'login'
                        ? "Don't have an account?"
                        : 'Already have an account?'}

                    <button
                        type="button"
                        onClick={switchMode}
                        disabled={loading}
                    >
                        {mode === 'login' ? 'Sign Up' : 'Login'}
                    </button>
                </div>

                <p className="auth-disclaimer">
                    InnerLens is an experimental screening project,
                    not a diagnostic tool.
                </p>

            </div>
        </section>
    )
}

export default Auth
