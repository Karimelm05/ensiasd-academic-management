import type { Metadata } from 'next'
import { Analytics } from '@vercel/analytics/next'
import '@fontsource-variable/plus-jakarta-sans'
import './globals.css'
import { Toaster } from '@/components/ui/toaster'

export const metadata: Metadata = {
  title: 'Tempus',
  description: 'Academic planning',
  icons: {
    icon: [
      { url: '/brand/tempus-icon-32.png', sizes: '32x32', type: 'image/png' },
      { url: '/brand/tempus-icon-64.png', sizes: '64x64', type: 'image/png' },
    ],
    apple: '/brand/tempus-icon-64.png',
  },
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en">
      <body className={`font-sans antialiased`}>
        {children}
        <Toaster />
        <Analytics />
      </body>
    </html>
  )
}
