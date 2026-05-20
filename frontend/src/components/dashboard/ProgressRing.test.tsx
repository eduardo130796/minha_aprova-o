import { render, screen } from '@testing-library/react'
import { ProgressRing } from './ProgressRing'
import { describe, it, expect } from 'vitest'

describe('ProgressRing', () => {
  it('renders the correct progress percentage', () => {
    render(<ProgressRing progress={45} />)
    expect(screen.getByText('45%')).toBeInTheDocument()
  })

  it('renders the label', () => {
    render(<ProgressRing progress={45} />)
    expect(screen.getByText('Edital')).toBeInTheDocument()
  })
})
