import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import DataExecutionPage from './DataExecutionPage';
import { api } from '../lib/api';

// Mock the API
jest.mock('../lib/api', () => ({
  api: {
    getCategories: jest.fn(),
    getEventsByCategory: jest.fn(),
    executeDataEvent: jest.fn(),
  },
}));

const mockApi = api as jest.Mocked<typeof api>;

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('DataExecutionPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders the page title', () => {
    mockApi.getCategories.mockResolvedValue([]);
    
    renderWithRouter(<DataExecutionPage />);
    
    expect(screen.getByText('Data Execution')).toBeInTheDocument();
  });

  it('loads categories on mount', async () => {
    const mockCategories = [
      { event_category: 'Newsletter' },
      { event_category: 'Campaign' },
      { event_category: 'Webinar' }
    ];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(mockApi.getCategories).toHaveBeenCalledTimes(1);
    });
  });

  it('displays categories in dropdown', async () => {
    const mockCategories = [
      { event_category: 'Newsletter' },
      { event_category: 'Campaign' },
      { event_category: 'Webinar' }
    ];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
      expect(screen.getByText('Campaign')).toBeInTheDocument();
      expect(screen.getByText('Webinar')).toBeInTheDocument();
    });
  });

  it('loads events when category is selected', async () => {
    const mockCategories = [{ event_category: 'Newsletter' }];
    const mockEvents = [
      {
        event_Id: '1',
        event_name: 'Monthly Newsletter',
        event_category: 'Newsletter',
        event_startdate: '2024-01-15T10:00:00'
      }
    ];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    mockApi.getEventsByCategory.mockResolvedValue(mockEvents);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
    });
    
    const categorySelect = screen.getByDisplayValue('-- Select a category --');
    fireEvent.change(categorySelect, { target: { value: 'Newsletter' } });
    
    await waitFor(() => {
      expect(mockApi.getEventsByCategory).toHaveBeenCalledWith('Newsletter');
    });
  });

  it('shows execution buttons when event is selected', async () => {
    const mockCategories = [{ event_category: 'Newsletter' }];
    const mockEvents = [
      {
        event_Id: '1',
        event_name: 'Monthly Newsletter',
        event_category: 'Newsletter',
        event_startdate: '2024-01-15T10:00:00'
      }
    ];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    mockApi.getEventsByCategory.mockResolvedValue(mockEvents);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
    });
    
    // Select category
    const categorySelect = screen.getByDisplayValue('-- Select a category --');
    fireEvent.change(categorySelect, { target: { value: 'Newsletter' } });
    
    await waitFor(() => {
      expect(screen.getByText('Monthly Newsletter')).toBeInTheDocument();
    });
    
    // Select event
    const eventSelect = screen.getByDisplayValue('-- Select an event --');
    fireEvent.change(eventSelect, { target: { value: '1' } });
    
    await waitFor(() => {
      expect(screen.getByText('Invite')).toBeInTheDocument();
      expect(screen.getByText('Reminder')).toBeInTheDocument();
      expect(screen.getByText('Simple Reminder')).toBeInTheDocument();
    });
  });

  it('executes event when button is clicked', async () => {
    const mockCategories = [{ event_category: 'Newsletter' }];
    const mockEvents = [
      {
        event_Id: '1',
        event_name: 'Monthly Newsletter',
        event_category: 'Newsletter',
        event_startdate: '2024-01-15T10:00:00'
      }
    ];
    const mockExecutionResult = {
      run_id: 'run-123',
      status: 'Succeeded',
      message: 'Successfully executed invite for event Monthly Newsletter',
      export_counts: {
        admin_count: 5,
        non_admin_count: 95,
        total_count: 100
      },
      file_paths: {
        admin_file: 'F:/reports/Newsletter/table1_admin_20240115_120000.xlsx',
        non_admin_file: 'F:/reports/Newsletter/table1_non_admin_20240115_120000.xlsx'
      }
    };
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    mockApi.getEventsByCategory.mockResolvedValue(mockEvents);
    mockApi.executeDataEvent.mockResolvedValue(mockExecutionResult);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
    });
    
    // Select category
    const categorySelect = screen.getByDisplayValue('-- Select a category --');
    fireEvent.change(categorySelect, { target: { value: 'Newsletter' } });
    
    await waitFor(() => {
      expect(screen.getByText('Monthly Newsletter')).toBeInTheDocument();
    });
    
    // Select event
    const eventSelect = screen.getByDisplayValue('-- Select an event --');
    fireEvent.change(eventSelect, { target: { value: '1' } });
    
    await waitFor(() => {
      expect(screen.getByText('Invite')).toBeInTheDocument();
    });
    
    // Click execute button
    const inviteButton = screen.getByText('Invite');
    fireEvent.click(inviteButton);
    
    await waitFor(() => {
      expect(mockApi.executeDataEvent).toHaveBeenCalledWith('1', 'invite');
    });
    
    await waitFor(() => {
      expect(screen.getByText('Execution Completed Successfully')).toBeInTheDocument();
      expect(screen.getByText('5')).toBeInTheDocument(); // admin count
      expect(screen.getByText('95')).toBeInTheDocument(); // non-admin count
      expect(screen.getByText('100')).toBeInTheDocument(); // total count
    });
  });

  it('shows error when execution fails', async () => {
    const mockCategories = [{ event_category: 'Newsletter' }];
    const mockEvents = [
      {
        event_Id: '1',
        event_name: 'Monthly Newsletter',
        event_category: 'Newsletter',
        event_startdate: '2024-01-15T10:00:00'
      }
    ];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    mockApi.getEventsByCategory.mockResolvedValue(mockEvents);
    mockApi.executeDataEvent.mockRejectedValue(new Error('Database connection failed'));
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
    });
    
    // Select category and event
    const categorySelect = screen.getByDisplayValue('-- Select a category --');
    fireEvent.change(categorySelect, { target: { value: 'Newsletter' } });
    
    await waitFor(() => {
      expect(screen.getByText('Monthly Newsletter')).toBeInTheDocument();
    });
    
    const eventSelect = screen.getByDisplayValue('-- Select an event --');
    fireEvent.change(eventSelect, { target: { value: '1' } });
    
    await waitFor(() => {
      expect(screen.getByText('Invite')).toBeInTheDocument();
    });
    
    // Click execute button
    const inviteButton = screen.getByText('Invite');
    fireEvent.click(inviteButton);
    
    await waitFor(() => {
      expect(screen.getByText('Execution failed: Database connection failed')).toBeInTheDocument();
    });
  });

  it('shows error when no event is selected', async () => {
    const mockCategories = [{ event_category: 'Newsletter' }];
    
    mockApi.getCategories.mockResolvedValue(mockCategories);
    
    renderWithRouter(<DataExecutionPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Newsletter')).toBeInTheDocument();
    });
    
    // Select category but not event
    const categorySelect = screen.getByDisplayValue('-- Select a category --');
    fireEvent.change(categorySelect, { target: { value: 'Newsletter' } });
    
    // Try to execute without selecting event
    await waitFor(() => {
      expect(screen.getByText('Invite')).toBeInTheDocument();
    });
    
    const inviteButton = screen.getByText('Invite');
    fireEvent.click(inviteButton);
    
    await waitFor(() => {
      expect(screen.getByText('Please select an event first')).toBeInTheDocument();
    });
  });
});
