import { useEffect, useRef } from 'react'

export function AmbientBackground() {
  const frame = useRef<number | null>(null)
  const mouse = useRef({ x: 50, y: 28 })
  const scrollY = useRef(0)

  useEffect(() => {
    const root = document.documentElement
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')

    const apply = () => {
      frame.current = null
      root.style.setProperty('--pointer-x', `${mouse.current.x}%`)
      root.style.setProperty('--pointer-y', `${mouse.current.y}%`)
      root.style.setProperty('--page-scroll', `${scrollY.current}px`)
      root.style.setProperty('--scroll-progress', `${Math.min(1, scrollY.current / Math.max(1, document.documentElement.scrollHeight - innerHeight))}`)
    }

    const schedule = () => {
      if (frame.current == null) frame.current = requestAnimationFrame(apply)
    }

    const onPointer = (event: PointerEvent) => {
      if (reduced.matches || event.pointerType === 'touch') return
      mouse.current = {
        x: (event.clientX / Math.max(innerWidth, 1)) * 100,
        y: (event.clientY / Math.max(innerHeight, 1)) * 100,
      }
      schedule()
    }

    const onScroll = () => {
      if (reduced.matches) return
      scrollY.current = window.scrollY
      schedule()
    }

    window.addEventListener('pointermove', onPointer, { passive: true })
    window.addEventListener('scroll', onScroll, { passive: true })
    scrollY.current = window.scrollY
    apply()

    return () => {
      window.removeEventListener('pointermove', onPointer)
      window.removeEventListener('scroll', onScroll)
      if (frame.current != null) cancelAnimationFrame(frame.current)
    }
  }, [])

  return (
    <div className="ambient-bg" aria-hidden="true">
      <div className="ambient-base" />
      <div className="ambient-cursor-glow" />
      <div className="ambient-parallax ambient-grid-far" />
      <div className="ambient-parallax ambient-grid-near" />
      <div className="ambient-orb ambient-orb-a" />
      <div className="ambient-orb ambient-orb-b" />
      <div className="ambient-orb ambient-orb-c" />
      <svg className="ambient-traces" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="traceGradientA" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="currentColor" stopOpacity="0" />
            <stop offset="0.45" stopColor="currentColor" stopOpacity="0.5" />
            <stop offset="1" stopColor="currentColor" stopOpacity="0" />
          </linearGradient>
        </defs>
        <g className="ambient-trace-group">
          <path d="M-80 180 H260 Q320 180 320 240 V310 H560 Q620 310 620 370 V430 H880" />
          <path d="M1660 250 H1320 Q1260 250 1260 310 V390 H1070 Q1010 390 1010 450 V520 H760" />
          <path d="M60 820 H330 Q390 820 390 755 V690 H690 Q750 690 750 625 V575 H1030" />
        </g>
        <g className="ambient-node-group">
          <circle cx="320" cy="310" r="5" />
          <circle cx="620" cy="430" r="5" />
          <circle cx="1260" cy="390" r="5" />
          <circle cx="1010" cy="520" r="5" />
          <circle cx="390" cy="690" r="5" />
          <circle cx="750" cy="575" r="5" />
        </g>
        <g className="ambient-signal-group">
          <circle r="5"><animateMotion dur="7s" repeatCount="indefinite" path="M-80 180 H260 Q320 180 320 240 V310 H560 Q620 310 620 370 V430 H880" /></circle>
          <circle r="5"><animateMotion dur="9s" begin="-3s" repeatCount="indefinite" path="M1660 250 H1320 Q1260 250 1260 310 V390 H1070 Q1010 390 1010 450 V520 H760" /></circle>
          <circle r="5"><animateMotion dur="8s" begin="-5s" repeatCount="indefinite" path="M60 820 H330 Q390 820 390 755 V690 H690 Q750 690 750 625 V575 H1030" /></circle>
        </g>
      </svg>
      <div className="ambient-vignette" />
    </div>
  )
}
