import type { SVGProps } from 'react'

export type IconName = 'sparkles' | 'expression' | 'minterms' | 'maxterms' | 'table' | 'check' | 'moon' | 'sun' | 'reset' | 'arrow' | 'shield' | 'gates' | 'copy' | 'download' | 'zoomIn' | 'zoomOut' | 'kmap'

type Props = SVGProps<SVGSVGElement> & { name: IconName }

export function Icon({ name, ...props }: Props) {
  const common = { width: 18, height: 18, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.9, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const }
  const path = (() => {
    switch (name) {
      case 'sparkles': return <><path d="m12 3 1.2 3.3L16.5 7.5l-3.3 1.2L12 12l-1.2-3.3-3.3-1.2 3.3-1.2L12 3Z"/><path d="m18.2 13 .8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8.8-2.2Z"/><path d="m5 14 .9 2.5 2.5.9-2.5.9L5 20.8l-.9-2.5-2.5-.9 2.5-.9L5 14Z"/></>
      case 'expression': return <><path d="M4 7h7"/><path d="M4 12h4"/><path d="M4 17h7"/><path d="m15 8 5 8"/><path d="m20 8-5 8"/></>
      case 'minterms': return <><path d="M5 18V6"/><path d="M5 6h5"/><path d="M5 12h4"/><path d="M14 8h6"/><path d="M17 5v6"/><path d="M14 17h6"/></>
      case 'maxterms': return <><path d="M5 18V6"/><path d="M5 6h5"/><path d="M5 12h4"/><path d="M14 8h6"/><path d="M17 5v6"/><path d="M14 14h6"/><path d="M14 18h6"/></>
      case 'kmap': return <><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/><path d="M10.5 10.5h3v3h-3z"/></>
      case 'table': return <><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M3 14h18M9 4v16M15 4v16"/></>
      case 'check': return <path d="m5 12 4 4L19 6"/>
      case 'moon': return <path d="M20 15.2A8 8 0 1 1 8.8 4 6.3 6.3 0 0 0 20 15.2Z"/>
      case 'sun': return <><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></>
      case 'reset': return <><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v6h6"/></>
      case 'arrow': return <><path d="M5 12h14"/><path d="m15 8 4 4-4 4"/></>
      case 'shield': return <><path d="M12 3 5 6v5c0 4.7 2.8 8 7 10 4.2-2 7-5.3 7-10V6l-7-3Z"/><path d="m9 12 2 2 4-4"/></>
      case 'gates': return <><path d="M3 7h4M3 17h4M17 12h4"/><path d="M7 4h3c4 0 7 3.6 7 8s-3 8-7 8H7V4Z"/><circle cx="18.5" cy="12" r="1.5"/></>
      case 'copy': return <><rect x="8" y="8" width="11" height="11" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></>
      case 'download': return <><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/></>
      case 'zoomIn': return <><circle cx="10" cy="10" r="6"/><path d="m15 15 5 5M10 7v6M7 10h6"/></>
      case 'zoomOut': return <><circle cx="10" cy="10" r="6"/><path d="m15 15 5 5M7 10h6"/></>
    }
  })()

  return <svg aria-hidden="true" {...common} {...props}>{path}</svg>
}
