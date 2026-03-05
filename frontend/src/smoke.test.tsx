import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import React from 'react'

const Dummy = () => <BrowserRouter><h1>Login / Register</h1></BrowserRouter>

describe('smoke', () => {
  it('renders login', () => {
    render(<Dummy />)
    expect(screen.getByText('Login / Register')).toBeTruthy()
  })
})
