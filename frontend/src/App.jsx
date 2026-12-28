import { useState, useRef, useEffect } from 'react'
import './App.css'
import PHQ9 from './components/PHQ9'
import Auth from './components/Auth'

function App() {
  const [page, setPage] = useState('home')
  const [text, setText] = useState('')
  const [facial, setFacial] = useState(null)
  const [result, setResult] = useState(null)
  const [phqResult, setPhqResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [consentAccepted, setConsentAccepted] = useState(false)
  const [assessmentStep, setAssessmentStep] = useState(1)

  const [authToken, setAuthToken] = useState(
    localStorage.getItem('innerlens_token')
  )
  const [authMode, setAuthMode] = useState(null)
  const [currentUser, setCurrentUser] = useState(null)
  const [authChecked, setAuthChecked] = useState(false)

  const videoRef = useRef(null)
  const featureGridRef = useRef(null)

  const audioRecorderRef = useRef(null)
  const videoRecorderRef = useRef(null)
  const audioChunksRef = useRef([])
  const videoChunksRef = useRef([])

  const [mediaStream, setMediaStream] = useState(null)
  const [cameraError, setCameraError] = useState('')
  const [cameraActive, setCameraActive] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const [audioBlob, setAudioBlob] = useState(null)
  const [videoBlob, setVideoBlob] = useState(null)

  // AUTH BUTTON STYLE
  const authButtonStyle = {
    padding: '12px 24px',
    borderRadius: '30px',
    border: '1px solid #a855f7',
    background: 'rgba(15, 10, 25, 0.9)',
    color: '#ffffff',
    fontSize: '14px',
    fontWeight: 600,
    cursor: 'pointer'
  }

  // LOGIN
  const handleLogin = (token, user) => {
    localStorage.setItem('innerlens_token', token)
    setAuthToken(token)
    setCurrentUser(user)
    setAuthMode(null)
    setPage('home')
  }

  // LOGOUT
  const handleLogout = async () => {
    try {
      await fetch('http://localhost:5001/api/logout', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authToken}`
        }
      })
    } catch (error) {
      console.error('Logout error:', error)
    }

    localStorage.removeItem('innerlens_token')
    setAuthToken(null)
    setCurrentUser(null)
    setAuthMode(null)
    setPage('home')
    setAssessmentStep(1)
    setAuthChecked(true)
  }

  // VERIFY LOGIN SESSION
  useEffect(() => {
    if (!authToken) {
      setCurrentUser(null)
      setAuthChecked(true)
      return
    }

    setAuthChecked(false)

    fetch('http://localhost:5001/api/me', {
      headers: {
        Authorization: `Bearer ${authToken}`
      }
    })
      .then(async response => {
        if (!response.ok) {
          throw new Error('Session expired')
        }
        return response.json()
      })
      .then(data => {
        setCurrentUser(data.user)
      })
      .catch(() => {
        localStorage.removeItem('innerlens_token')
        setAuthToken(null)
        setCurrentUser(null)
      })
      .finally(() => {
        setAuthChecked(true)
      })
  }, [authToken])

  // PREVENT ACCESS TO INNER PAGES WITHOUT LOGIN
  useEffect(() => {
    if (authChecked && !currentUser && page !== 'home') {
      setPage('home')
    }
  }, [authChecked, currentUser, page])

  // HOME FEATURE CARDS - REPEATING SCROLL ANIMATION
// REPEATING FEATURE CARDS ANIMATION
useEffect(() => {
  if (page !== 'home' && page !== 'resources') return

  const section = featureGridRef.current
  if (!section) return

  section.classList.remove('show')

  const observer = new IntersectionObserver(
    ([entry]) => {
      if (entry.isIntersecting) {
        section.classList.add('show')
      } else {
        section.classList.remove('show')
      }
    },
    { threshold: 0.15 }
  )

  observer.observe(section)

  return () => observer.disconnect()
}, [page])

  // STOP MEDIA STREAM ON CLEANUP
  useEffect(() => {
    return () => {
      mediaStream?.getTracks().forEach(track => track.stop())
    }
  }, [mediaStream])

  // CAMERA VIDEO PREVIEW
  useEffect(() => {
    if (videoRef.current && mediaStream) {
      videoRef.current.srcObject = mediaStream
    }
  }, [mediaStream, cameraActive, assessmentStep])

  const navigation = [
    { id: 'home', icon: '⌂', label: 'Home' },
    { id: 'assessment', icon: '⌁', label: 'Assessment' },
    { id: 'results', icon: '▥', label: 'Results' },
    { id: 'about', icon: 'ⓘ', label: 'About' },
    { id: 'resources', icon: '♡', label: 'Resources' },
    { id: 'help', icon: '?', label: 'Help' }
  ]

  // START CAMERA
  const startCamera = async () => {
    try {
      setCameraError('')

      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true
      })

      setMediaStream(stream)
      setCameraActive(true)

      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
    } catch {
      setCameraError(
        'Camera or microphone access denied. Please allow permissions.'
      )
    }
  }

  // STOP CAMERA
  const stopCamera = () => {
    if (isRecording) {
      stopRecording()
    }

    mediaStream?.getTracks().forEach(track => track.stop())
    setMediaStream(null)
    setCameraActive(false)
  }

  // START AUDIO AND VIDEO RECORDING
  const startRecording = () => {
    if (!mediaStream) return

    audioChunksRef.current = []
    videoChunksRef.current = []

    setAudioBlob(null)
    setVideoBlob(null)

    const audioStream = new MediaStream(mediaStream.getAudioTracks())
    const videoStream = new MediaStream(mediaStream.getVideoTracks())

    const audioRecorder = new MediaRecorder(audioStream)
    const videoRecorder = new MediaRecorder(videoStream)

    audioRecorderRef.current = audioRecorder
    videoRecorderRef.current = videoRecorder

    audioRecorder.ondataavailable = event => {
      if (event.data.size > 0) {
        audioChunksRef.current.push(event.data)
      }
    }

    videoRecorder.ondataavailable = event => {
      if (event.data.size > 0) {
        videoChunksRef.current.push(event.data)
      }
    }

    audioRecorder.onstop = () => {
      setAudioBlob(
        new Blob(audioChunksRef.current, {
          type: audioRecorder.mimeType
        })
      )
    }

    videoRecorder.onstop = () => {
      setVideoBlob(
        new Blob(videoChunksRef.current, {
          type: videoRecorder.mimeType
        })
      )
    }

    audioRecorder.start()
    videoRecorder.start()

    setIsRecording(true)
  }

  // STOP RECORDING
  const stopRecording = () => {
    if (audioRecorderRef.current?.state === 'recording') {
      audioRecorderRef.current.stop()
    }

    if (videoRecorderRef.current?.state === 'recording') {
      videoRecorderRef.current.stop()
    }

    setIsRecording(false)
  }

  // SUBMIT ASSESSMENT
  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!text.trim()) {
      setError('Please share your thoughts before submitting.')
      return
    }

    if (!audioBlob) {
      setError('Please record your voice before submitting.')
      return
    }

    if (!videoBlob) {
      setError('Please complete your webcam recording before submitting.')
      return
    }

    if (!consentAccepted) {
      setError('Please provide your consent before continuing.')
      return
    }

    setError('')
    setResult(null)
    setLoading(true)

    const formData = new FormData()
    formData.append('text', text)
    formData.append('audio', audioBlob, 'innerlens-recording.webm')
    formData.append('facial_video', videoBlob, 'innerlens-video.webm')

    try {
      const response = await fetch('http://localhost:5001/api/predict', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${authToken}`
        },
        body: formData
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Assessment failed.')
      }

      setResult(data)
      setPage('results')
    } catch (err) {
      setError(err.message || 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  // PAGE RENDERING
  const renderPage = () => {
    switch (page) {
      case 'home':
        return (
          <section className="home-page">
            <div className="hero">
              <div className="hero-copy">
                <span className="eyebrow">
                  ✦ MULTIMODAL EMOTIONAL WELL-BEING
                </span>

                <h1>
                  Inner<span>Lens</span>
                </h1>

                <h2>See Beyond Expressions.</h2>

                <p>
                  Your thoughts. Your voice. Your expressions.
                  Explore a deeper perspective on emotional well-being
                  through an experimental multimodal screening experience.
                </p>

                <button
                  onClick={() => {
                    if (currentUser) {
                      setPage('assessment')
                    } else {
                      setAuthMode('login')
                    }
                  }}
                >
                  Begin Your Journey <span>→</span>
                </button>

                <div className="hero-note">
                  Your feelings matter. Take a moment for yourself.
                </div>
              </div>

              <div
                className="hero-visual neural-hero"
                aria-label="Interactive neural face illustration"
              >
                <div className="face-image-stack">
                  <img
                    src="/face-hidden.png"
                    alt="Human face with hidden brain"
                    className="face-image face-hidden"
                  />

                  <img
                    src="/face-brain.png"
                    alt="Human face revealing a glowing brain"
                    className="face-image face-brain"
                  />
                </div>
              </div>
            </div>

            {/* FOUR HOME FEATURE CARDS - PRESERVED */}
            <div className="feature-grid reveal-cards" ref={featureGridRef}>

  <article className="feature-card">
    <div className="feature-icon">✍️</div>
    <h3>Text Analysis</h3>
    <p>Understand emotional patterns through written responses and language analysis.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">🎙️</div>
    <h3>Voice Analysis</h3>
    <p>Explore vocal patterns and audio features to identify emotional indicators.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">🧠</div>
    <h3>Facial Analysis</h3>
    <p>Observe facial expressions and movement patterns through video analysis.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">📋</div>
    <h3>PHQ-9 Assessment</h3>
    <p>Include questionnaire responses as one part of the overall screening process.</p>
  </article>

</div>

            <div className="notice">
              InnerLens provides experimental screening indicators,
              not a medical diagnosis.
            </div>
          </section>
        )

      case 'assessment':
        return (
          <section className="assessment-page">
            <div className="assessment-top">
              <button
                className="assessment-back"
                onClick={() => setPage('home')}
              >
                ← Back to Home
              </button>

              <div className="assessment-progress">
                <span>PROGRESS</span>
                <strong>STEP {assessmentStep} / 4</strong>

                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{ width: `${assessmentStep * 25}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="assessment-layout">
              <aside className="assessment-steps">
                <div className="assessment-brand">
                  <span>✧</span> InnerLens
                </div>

                {[
                  {
                    id: 1,
                    icon: '◉',
                    title: 'Your Thoughts',
                    desc: 'Share your experience'
                  },
                  {
                    id: 2,
                    icon: '♫',
                    title: 'Voice Check',
                    desc: 'Speak for a moment'
                  },
                  {
                    id: 3,
                    icon: '◎',
                    title: 'Facial Scan',
                    desc: 'Look at the camera'
                  },
                  {
                    id: 4,
                    icon: '♡',
                    title: 'PHQ-9',
                    desc: 'Answer 9 questions'
                  }
                ].map(item => (
                  <button
                    type="button"
                    key={item.id}
                    className={`assessment-step ${
                      assessmentStep === item.id ? 'active' : ''
                    } ${
                      assessmentStep > item.id ? 'completed' : ''
                    }`}
                    onClick={() => {
                      if (item.id < assessmentStep) {
                        setAssessmentStep(item.id)
                      }
                    }}
                    disabled={item.id > assessmentStep}
                  >
                    <span className="step-icon">
                      {assessmentStep > item.id ? '✓' : item.icon}
                    </span>

                    <span className="step-copy">
                      <strong>{item.title}</strong>
                      <small>{item.desc}</small>
                    </span>
                  </button>
                ))}
              </aside>

              <div className="assessment-main">
                {assessmentStep === 1 && (
                  <div className="assessment-panel">
                    <span className="eyebrow">
                      STEP 01 / YOUR THOUGHTS
                    </span>

                    <h1>How are you feeling today?</h1>

                    <p>
                      Your thoughts matter. Take a moment and share
                      what has been on your mind recently.
                    </p>

                    <label className="assessment-label">
                      Share your thoughts
                    </label>

                    <textarea
                      className="thought-input"
                      value={text}
                      onChange={e => setText(e.target.value)}
                      placeholder="Type here... Tell us how you have been feeling."
                      required
                    />

                    <div className="assessment-panel-footer">
                      <span>
                        Your response is part of your screening session.
                      </span>

                      <button
                        type="button"
                        disabled={!text.trim()}
                        onClick={() => setAssessmentStep(2)}
                      >
                        Next Step <span>→</span>
                      </button>
                    </div>
                  </div>
                )}

                {assessmentStep === 2 && (
                  <div className="assessment-panel">
                    <span className="eyebrow">
                      STEP 02 / VOICE CHECK
                    </span>

                    <h1>Let's hear your voice.</h1>

                    <p>
                      Speak naturally about your day. Your recording
                      will be used to explore acoustic patterns.
                    </p>

                    <div className="voice-recording-panel">
                      <div className="voice-icon">♫</div>

                      <h2>
                        {isRecording
                          ? 'Recording Your Voice'
                          : 'Ready to Record'}
                      </h2>

                      <p>
                        {isRecording
                          ? 'Speak naturally. Take your time.'
                          : 'Enable your microphone and begin when ready.'}
                      </p>

                      <div
                        className={`audio-wave ${
                          isRecording ? 'recording' : ''
                        }`}
                      >
                        {Array.from({ length: 35 }).map((_, i) => (
                          <span
                            key={i}
                            style={{
                              height: `${12 + ((i * 17 + 13) % 42)}px`
                            }}
                          />
                        ))}
                      </div>

                      {!cameraActive ? (
                        <button
                          type="button"
                          onClick={startCamera}
                          className="record-button"
                        >
                          Enable Microphone & Camera
                        </button>
                      ) : (
                        <div className="record-actions">
                          {!isRecording ? (
                            <button
                              type="button"
                              onClick={startRecording}
                              className="record-button"
                            >
                              ⏺ Start Recording
                            </button>
                          ) : (
                            <button
                              type="button"
                              onClick={stopRecording}
                              className="record-button stop-record"
                            >
                              ■ Stop Recording
                            </button>
                          )}
                        </div>
                      )}

                      {isRecording && (
                        <p className="recording-indicator">
                          <span className="recording-dot"></span>
                          Recording in progress...
                        </p>
                      )}

                      {!isRecording && audioBlob && (
                        <p className="recording-ready">
                          ✓ Voice recording captured
                        </p>
                      )}

                      {cameraError && (
                        <p className="error">{cameraError}</p>
                      )}
                    </div>

                    <div className="assessment-panel-footer">
                      <button
                        type="button"
                        className="secondary-step-button"
                        onClick={() => setAssessmentStep(1)}
                      >
                        ← Back
                      </button>

                      <button
                        type="button"
                        disabled={!audioBlob}
                        onClick={() => setAssessmentStep(3)}
                      >
                        Next Step →
                      </button>
                    </div>
                  </div>
                )}

                {assessmentStep === 3 && (
                  <div className="assessment-panel">
                    <span className="eyebrow">
                      STEP 03 / FACIAL SCAN
                    </span>

                    <h1>Let's continue with facial data.</h1>

                    <p>
                      Your camera preview and OpenFace facial feature
                      data are used for this experimental screening.
                    </p>

                    <div className="facial-session">
                      <div className="facial-camera">
                        {cameraActive ? (
                          <video
                            ref={videoRef}
                            autoPlay
                            muted
                            playsInline
                          />
                        ) : (
                          <div className="camera-placeholder">
                            <span>◎</span>
                            <p>Camera is currently off</p>
                          </div>
                        )}

                        {cameraActive && (
                          <span className="camera-live">● LIVE</span>
                        )}
                      </div>

                      <div className="facial-upload">
                        <span className="upload-symbol">◎</span>

                        <h3>Automatic Facial Processing</h3>

                        <p>
                          Your webcam recording will be processed through
                          OpenFace to extract facial geometry features.
                        </p>

                        {videoBlob ? (
                          <p className="recording-ready">
                            ✓ Webcam recording captured successfully
                          </p>
                        ) : (
                          <p className="error">
                            No webcam recording found. Please go back and
                            record again.
                          </p>
                        )}
                      </div>
                    </div>

                    <p className="facial-note">
                      Your recorded video is processed automatically using
                      OpenFace. No manual CSV upload is required.
                    </p>

                    <div className="assessment-panel-footer">
                      <button
                        type="button"
                        className="secondary-step-button"
                        onClick={() => setAssessmentStep(2)}
                      >
                        ← Back
                      </button>

                      <button
                        type="button"
                        disabled={!videoBlob}
                        onClick={() => setAssessmentStep(4)}
                      >
                        Next Step →
                      </button>
                    </div>
                  </div>
                )}

                {assessmentStep === 4 && (
                  <div className="assessment-panel phq-step-panel">
                    <span className="eyebrow">
                      STEP 04 / SELF-ASSESSMENT
                    </span>

                    <h1>A moment for self-reflection.</h1>

                    <p>
                      Answer the following nine questions based on
                      your experiences over the last two weeks.
                    </p>

                    <PHQ9 onComplete={data => setPhqResult(data)} />

                    {phqResult && (
                      <div className="result-card">
                        <h3>PHQ-9 completed</h3>
                        <p>Your score: {phqResult.score}/27</p>
                        <p>Screening band: {phqResult.severity}</p>
                      </div>
                    )}

                    <div className="consent-box">
                      <input
                        type="checkbox"
                        checked={consentAccepted}
                        onChange={e =>
                          setConsentAccepted(e.target.checked)
                        }
                      />

                      <span>
                        I understand that my responses and uploaded files
                        contain personal information. I consent to their
                        use for this experimental screening. I understand
                        that InnerLens is not a diagnostic tool.
                      </span>
                    </div>

                    <div className="assessment-panel-footer">
                      <button
                        type="button"
                        className="secondary-step-button"
                        onClick={() => setAssessmentStep(3)}
                      >
                        ← Back
                      </button>

                      <button
                        type="button"
                        disabled={loading || !consentAccepted}
                        onClick={() =>
                          handleSubmit({ preventDefault: () => {} })
                        }
                      >
                        {loading
                          ? 'Analyzing...'
                          : 'Complete Assessment →'}
                      </button>
                    </div>

                    {error && <p className="error">{error}</p>}
                  </div>
                )}
              </div>
            </div>
          </section>
        )

      case 'results':
        return (
          <section className="page-content">
            <div className="page-heading">
              <span className="eyebrow">
                YOUR ASSESSMENT SUMMARY
              </span>

              <h1>Results & Insights</h1>

              <p>
                Review your available experimental screening information.
              </p>
            </div>

            {result ? (
              <div className="result-card">
                <span className="eyebrow">
                  MULTIMODAL MODEL OUTPUT
                </span>

                <h2>Experimental Screening Indicator</h2>
                <h3>{result.screening_result}</h3>

                <p>
                  Model indicator: {result.risk_probability}%
                </p>

                <h4>Modality Scores</h4>

                {Object.entries(result.modality_scores || {}).map(
                  ([name, score]) => (
                    <p key={name}>
                      {name.toUpperCase()}: {score}%
                    </p>
                  )
                )}

                <p className="notice">{result.notice}</p>
              </div>
            ) : (
              <div className="empty-state">
                <h2>No multimodal result yet</h2>

                <p>
                  Complete the multimodal assessment to view
                  the current model output.
                </p>

                <button onClick={() => setPage('assessment')}>
                  Start Assessment
                </button>
              </div>
            )}

            {phqResult ? (
              <div className="result-card">
                <span className="eyebrow">
                  SELF-REPORTED QUESTIONNAIRE
                </span>

                <h2>PHQ-9 Self-Assessment</h2>
                <h3>{phqResult.score} / 27</h3>
                <p>Screening band: {phqResult.severity}</p>

                <p className="notice">
                  This questionnaire is a screening aid, not a diagnosis.
                  Discuss concerns with a qualified professional.
                </p>
              </div>
            ) : (
              <div className="empty-state">
                <h2>PHQ-9 not completed</h2>

                <p>
                  Complete the questionnaire to view your
                  self-assessment score.
                </p>

                <button onClick={() => setPage('assessment')}>
                  Take PHQ-9
                </button>
              </div>
            )}
          </section>
        )

      case 'about':
        return (
          <section className="page-content info-page">
            <span className="eyebrow">ABOUT THE PROJECT</span>

            <h1>Technology with empathy.</h1>

            <p>
              InnerLens is an experimental multimodal emotional
              well-being and possible depression-risk screening
              project designed with college students in mind.
            </p>

            <p>
              It explores text patterns, voice features, facial
              geometry observations and self-reported questionnaire
              responses.
            </p>

            <p>
              The aim is to explore multiple indicators together
              rather than relying on a single type of input.
            </p>

            <p className="notice">
              InnerLens does not diagnose depression or replace
              a mental health professional. Its model outputs
              are experimental screening indicators.
            </p>
          </section>
        )

      case 'resources':
        return (
          <section className="page-content info-page">
            <span className="eyebrow">YOU ARE NOT ALONE</span>

            <h1>Your well-being matters.</h1>

          <div className="feature-grid reveal-cards" ref={featureGridRef}>

  <article className="feature-card">
    <div className="feature-icon">✍️</div>
    <h3>Text Analysis</h3>
    <p>Understand emotional patterns through written responses and language analysis.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">🎙️</div>
    <h3>Voice Analysis</h3>
    <p>Explore vocal patterns and audio features to identify emotional indicators.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">🧠</div>
    <h3>Facial Analysis</h3>
    <p>Observe facial expressions and movement patterns through video analysis.</p>
  </article>

  <article className="feature-card">
    <div className="feature-icon">📋</div>
    <h3>PHQ-9 Assessment</h3>
    <p>Include questionnaire responses as one part of the overall screening process.</p>
  </article>

</div>
          </section>
        )

      case 'help':
        return (
          <section className="page-content info-page">
            <span className="eyebrow">INNERLENS SUPPORT</span>

            <h1>How can we help?</h1>

            <h3>What files are accepted?</h3>

            <p>
              The current backend accepts WAV, MP3, M4A or FLAC
              audio files and an OpenFace CLNF CSV facial feature file.
            </p>

            <h3>Is this a diagnosis?</h3>

            <p>
              No. InnerLens is an experimental screening project,
              not a diagnostic tool.
            </p>

            <h3>What is PHQ-9?</h3>

            <p>
              A nine-question self-report screening questionnaire
              about experiences over the last two weeks.
            </p>

            <h3>Does InnerLens monitor me continuously?</h3>

            <p>
              No. Camera and microphone access starts only when
              you choose to enable them for an assessment session.
            </p>
          </section>
        )

      default:
        return null
    }
  }

  // WAIT FOR LOGIN VERIFICATION
  if (!authChecked) {
    return <div className="auth-loading">Loading...</div>
  }

  // SHOW LOGIN / SIGNUP PAGE
  if (authMode) {
    return (
      <Auth
        key={authMode}
        initialMode={authMode}
        onLogin={handleLogin}
        onClose={() => setAuthMode(null)}
      />
    )
  }

  return (
    <div className="app-layout">
      {/* SIDEBAR - ONLY FOR LOGGED-IN USERS ON INNER PAGES */}
      {currentUser && page !== 'home' && (
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-symbol">◎</div>

            <h2>
              Inner<span>Lens</span>
            </h2>

            <small>See Beyond Expressions</small>
          </div>

          <nav>
            {navigation.map(item => (
              <button
                key={item.id}
                className={
                  page === item.id ? 'nav-item active' : 'nav-item'
                }
                onClick={() => setPage(item.id)}
              >
                <span>{item.icon}</span>
                {item.label}
              </button>
            ))}
          </nav>

          <div className="sidebar-note">
            Your well-being matters <span>♥</span>
          </div>
        </aside>
      )}

      <main className="main-content">
        {/* HOME PAGE LOGIN / SIGNUP / LOGOUT BUTTONS */}
        {page === 'home' && (
          <div
            className="home-topbar"
            style={{
              position: 'fixed',
              top: '25px',
              right: '35px',
              zIndex: 99999,
              display: 'flex',
              justifyContent: 'flex-end',
              width: 'auto',
              visibility: 'visible',
              opacity: 1
            }}
          >
            <div
              className="topbar-user"
              style={{
                display: 'flex',
                gap: '12px',
                alignItems: 'center'
              }}
            >
              {currentUser ? (
                <button
                  type="button"
                  onClick={handleLogout}
                  style={authButtonStyle}
                >
                  ↗ Logout
                </button>
              ) : (
                <>
                  <button
                    type="button"
                    onClick={() => setAuthMode('login')}
                    style={authButtonStyle}
                  >
                    Login
                  </button>

                  <button
                    type="button"
                    onClick={() => setAuthMode('signup')}
                    style={{
                      ...authButtonStyle,
                      background: '#a855f7',
                      border: '1px solid #a855f7'
                    }}
                  >
                    Sign Up
                  </button>
                </>
              )}
            </div>
          </div>
        )}

        {renderPage()}

        <footer>
          InnerLens is an experimental screening project,
          not a diagnostic tool.
        </footer>
      </main>
    </div>
  )
}

export default App