import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import LoginPage from './LoginPage';

describe('LoginPage', () => {
  it('shows login disabled message', () => {
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    expect(screen.getByText('Login Disabled')).toBeInTheDocument();
    expect(screen.getByText(/Login is currently disabled/i)).toBeInTheDocument();
  });
});
