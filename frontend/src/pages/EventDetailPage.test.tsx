import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import EventDetailPage from './EventDetailPage';
import * as apiModule from '../lib/api';
import { vi } from 'vitest';

describe('EventDetailPage', () => {
  const mockEvent = {
    event: { event_id: '1', event_name: 'Test Event', status: 'Active' },
    versions: [{ version_id: 'v1', version_no: 1, reportmethod: 'auto', tablename: 'tbl', tags: 'tag' }],
    criteria: [{ criteria_id: 'c1', criteriacolumn: 'col', data_type: 'string', operator: '=', start: 'a', end: 'b', criteriatype: 'type' }],
  };

  it('renders event details', async () => {
    vi.spyOn(apiModule.api, 'getEvent').mockResolvedValueOnce(mockEvent);
    render(
      <MemoryRouter initialEntries={["/events/1"]}>
        <Routes>
          <Route path="/events/:id" element={<EventDetailPage />} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText(/Loading/i)).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('Test Event')).toBeInTheDocument();
      expect(screen.getByText('v1')).toBeInTheDocument();
      expect(screen.getByText('col')).toBeInTheDocument();
    });
  });

  it('executes event and shows run link', async () => {
    vi.spyOn(apiModule.api, 'getEvent').mockResolvedValueOnce(mockEvent);
    vi.spyOn(apiModule.api, 'executeEvent').mockResolvedValueOnce({ run_id: 'run123' });
    render(
      <MemoryRouter initialEntries={["/events/1"]}>
        <Routes>
          <Route path="/events/:id" element={<EventDetailPage />} />
        </Routes>
      </MemoryRouter>
    );
    await waitFor(() => screen.getByText('Run Invite'));
    fireEvent.click(screen.getByText('Run Invite'));
    await waitFor(() => {
      expect(apiModule.api.executeEvent).toHaveBeenCalledWith('1', { kind: 'invite' });
      expect(screen.getByText('View Run')).toBeInTheDocument();
    });
  });
});
