import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'

describe('test setup', () => {
  it('renders a component', () => {
    render(<h1>Hello Abadanesh</h1>)
    expect(screen.getByText('Hello Abadanesh')).toBeInTheDocument()
  })
})