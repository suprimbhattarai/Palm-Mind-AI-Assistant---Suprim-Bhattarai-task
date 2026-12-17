import { useCallback, useEffect, useState } from "react";
import {
  CalendarDays,
  RefreshCw,
  User,
  Mail,
  Clock,
  CheckCircle2,
  XCircle,
  AlertCircle,
  LoaderCircle,
} from "lucide-react";

import { getBookings, cancelBooking } from "../services/api";

function Bookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [cancellingId, setCancellingId] = useState(null);

  const loadBookings = useCallback(async () => {
    try {
      setError("");
      const data = await getBookings();
      setBookings(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load bookings.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadBookings();
  }, [loadBookings]);

  const handleCancel = async (booking) => {
    const confirmed = window.confirm(
      `Cancel the interview booking for ${booking.candidate_name}?`,
    );

    if (!confirmed) return;

    try {
      setCancellingId(booking.id);
      setError("");

      await cancelBooking(booking.id);
      await loadBookings();
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to cancel booking.");
    } finally {
      setCancellingId(null);
    }
  };

  const formatDate = (value) => {
    return new Date(value).toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  const formatTime = (value) => {
    return new Date(value).toLocaleTimeString(undefined, {
      hour: "2-digit",
      minute: "2-digit",
      timeZoneName: "short",
    });
  };

  const confirmedCount = bookings.filter(
    (booking) => booking.status === "confirmed",
  ).length;

  const cancelledCount = bookings.filter(
    (booking) => booking.status === "cancelled",
  ).length;

  return (
    <div className="bookings-page">
      <div className="page-header">
        <div>
          <h1>Interview Bookings</h1>
          <p>Manage candidate interview appointments.</p>
        </div>

        <button
          className="refresh-button"
          onClick={loadBookings}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <div className="booking-stats">
        <div className="booking-stat-card">
          <CalendarDays size={22} />
          <div>
            <span>Total Bookings</span>
            <h2>{bookings.length}</h2>
          </div>
        </div>

        <div className="booking-stat-card">
          <CheckCircle2 size={22} />
          <div>
            <span>Confirmed</span>
            <h2>{confirmedCount}</h2>
          </div>
        </div>

        <div className="booking-stat-card">
          <XCircle size={22} />
          <div>
            <span>Cancelled</span>
            <h2>{cancelledCount}</h2>
          </div>
        </div>
      </div>

      {error && (
        <div className="error-message">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <div className="bookings-panel">
        <div className="bookings-panel-header">
          <h2>All Bookings</h2>
          <span>{bookings.length} records</span>
        </div>

        {loading ? (
          <div className="bookings-message">
            <LoaderCircle className="spin" size={22} />
            Loading bookings...
          </div>
        ) : bookings.length === 0 ? (
          <div className="bookings-message">
            <CalendarDays size={30} />
            <p>No interview bookings found.</p>
          </div>
        ) : (
          <div className="bookings-table-wrapper">
            <table className="bookings-table">
              <thead>
                <tr>
                  <th>Candidate</th>
                  <th>Interview Date</th>
                  <th>Interview Time</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {bookings.map((booking) => (
                  <tr key={booking.id}>
                    <td>
                      <div className="booking-candidate">
                        <User size={17} />
                        <div>
                          <strong>{booking.candidate_name}</strong>
                          <span>
                            <Mail size={13} />
                            {booking.candidate_email}
                          </span>
                        </div>
                      </div>
                    </td>

                    <td>{formatDate(booking.interview_datetime)}</td>

                    <td>
                      <span className="booking-time">
                        <Clock size={14} />
                        {formatTime(booking.interview_datetime)}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`booking-status ${
                          booking.status === "confirmed"
                            ? "booking-confirmed"
                            : "booking-cancelled"
                        }`}
                      >
                        {booking.status}
                      </span>
                    </td>

                    <td>
                      {booking.status === "confirmed" ? (
                        <button
                          className="cancel-booking-button"
                          disabled={cancellingId === booking.id}
                          onClick={() => handleCancel(booking)}
                        >
                          {cancellingId === booking.id
                            ? "Cancelling..."
                            : "Cancel"}
                        </button>
                      ) : (
                        <span className="booking-no-action">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default Bookings;
