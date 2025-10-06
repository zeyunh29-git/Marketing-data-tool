import { render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import EventsPage from './EventsPage';
import * as apiModule from '../lib/api';
import { vi } from 'vitest';

const mockEvents = [
  { event_id: '1', event_name: 'Test Event', status: 'Active', updated_at: '2024-06-01T22:00:00Z' },
  { event_id: '2', event_name: 'Another Event', status: null, updated_at: null },
];

describe('EventsPage', () => {
  it('lists events properly', async () => {
    vi.spyOn(apiModule.api, 'listEvents').mockResolvedValueOnce(mockEvents);
    render(
      <MemoryRouter>
        <EventsPage />
      </MemoryRouter>
    );
    expect(screen.getByText(/Loading events/i)).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('Test Event')).toBeInTheDocument();
      expect(screen.getByText('Another Event')).toBeInTheDocument();
      expect(screen.getByText('Create New Event')).toBeInTheDocument();
    });
  });
});
