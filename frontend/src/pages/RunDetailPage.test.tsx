import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import RunDetailPage from './RunDetailPage';
import * as apiModule from '../lib/api';
import { vi } from 'vitest';

describe('RunDetailPage', () => {
  const mockRun = {
    run_id: 'run1',
    event_name: 'Test Event',
    status: 'Succeeded',
    started_at: '2024-06-01T12:00:00Z',
    finished_at: '2024-06-01T12:10:00Z',
    artifact_path: '/artifact.xlsx',
  };

  it('renders run details and enables download', async () => {
    vi.spyOn(apiModule.api, 'runStatus').mockResolvedValueOnce(mockRun);
    const openSpy = vi.spyOn(window, 'open').mockImplementation(() => null);
    render(
      <MemoryRouter initialEntries={["/runs/run1"]}>
        <RunDetailPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText('Run run1')).toBeInTheDocument();
      expect(screen.getByText('Download XLSX')).toBeInTheDocument();
    });
    fireEvent.click(screen.getByText('Download XLSX'));
    expect(openSpy).toHaveBeenCalled();
  });

  it('shows loading and error states', async () => {
    vi.spyOn(apiModule.api, 'runStatus').mockRejectedValueOnce(new Error('fail'));
    render(
      <MemoryRouter initialEntries={["/runs/run1"]}>
        <RunDetailPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText('fail')).toBeInTheDocument();
    });
  });
});
