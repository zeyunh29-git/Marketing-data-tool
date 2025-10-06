import { render, screen, waitFor } from '@testing-library/react';
import Dashboard from './Dashboard';
import * as apiModule from '../lib/api';
import { vi } from 'vitest';

const mockStats = {
  totalEvents: { count: 2 },
  totalMembers: { count: 100 },
  accumMembers: { count: 30 },
  pensionMembers: { count: 70 },
};
const mockEvents = [
  { event_id: '1', event_name: 'Test Event', status: 'Active', updated_at: '2024-06-01T22:00:00Z' },
  { event_id: '2', event_name: 'Another Event', status: null, updated_at: null },
];

describe('Dashboard', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('renders stats and events', async () => {
    vi.spyOn(apiModule.api, 'listEvents').mockResolvedValueOnce(mockEvents);
    vi.spyOn(apiModule.api, 'totalEvents').mockResolvedValueOnce(mockStats.totalEvents);
    vi.spyOn(apiModule.api, 'totalMembers').mockResolvedValueOnce(mockStats.totalMembers);
    vi.spyOn(apiModule.api, 'accumMembers').mockResolvedValueOnce(mockStats.accumMembers);
    vi.spyOn(apiModule.api, 'pensionMembers').mockResolvedValueOnce(mockStats.pensionMembers);
    render(<Dashboard />);
    expect(screen.getByText(/Loading dashboard/i)).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText('Total Events')).toBeInTheDocument();
      expect(screen.getByText('Total Members')).toBeInTheDocument();
      expect(screen.getByText('Accum Members')).toBeInTheDocument();
      expect(screen.getByText('Pension Members')).toBeInTheDocument();
      expect(screen.getByText('Test Event')).toBeInTheDocument();
      expect(screen.getByText('Another Event')).toBeInTheDocument();
    });
  });

  it('shows error message if API fails', async () => {
    vi.spyOn(apiModule.api, 'listEvents').mockRejectedValueOnce(new Error('fail'));
    vi.spyOn(apiModule.api, 'totalEvents').mockResolvedValueOnce(mockStats.totalEvents);
    vi.spyOn(apiModule.api, 'totalMembers').mockResolvedValueOnce(mockStats.totalMembers);
    vi.spyOn(apiModule.api, 'accumMembers').mockResolvedValueOnce(mockStats.accumMembers);
    vi.spyOn(apiModule.api, 'pensionMembers').mockResolvedValueOnce(mockStats.pensionMembers);
    render(<Dashboard />);
    await waitFor(() => {
      expect(screen.getByText(/Error loading dashboard/i)).toBeInTheDocument();
      expect(screen.getByText(/fail/i)).toBeInTheDocument();
    });
  });
});
