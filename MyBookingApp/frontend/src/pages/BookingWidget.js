import { useState, useEffect } from "react";
import axios from "axios";
import { Calendar } from "@/components/ui/calendar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { format } from "date-fns";
import { CalendarDays, Clock, User, ArrowLeft, ArrowRight, Check, Loader2 } from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

export default function BookingWidget() {
  const [step, setStep] = useState(0);
  const [services, setServices] = useState([]);
  const [settings, setSettings] = useState(null);
  const [selectedService, setSelectedService] = useState(null);
  const [selectedDate, setSelectedDate] = useState(null);
  const [slots, setSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [form, setForm] = useState({ name: "", email: "", phone: "", notes: "" });
  const [submitting, setSubmitting] = useState(false);
  const [booking, setBooking] = useState(null);
  const [loadingSlots, setLoadingSlots] = useState(false);

  useEffect(() => {
    axios.get(`${API}/widget/services`).then((r) => setServices(r.data));
    axios.get(`${API}/widget/settings`).then((r) => setSettings(r.data));
  }, []);

  useEffect(() => {
    if (selectedService && selectedDate) {
      setLoadingSlots(true);
      setSelectedSlot(null);
      const ds = format(selectedDate, "yyyy-MM-dd");
      axios.get(`${API}/widget/slots`, { params: { service_id: selectedService.id, date: ds } })
        .then((r) => setSlots(r.data))
        .finally(() => setLoadingSlots(false));
    }
  }, [selectedService, selectedDate]);

  const handleBook = async () => {
    if (!form.name || !form.email) return;
    setSubmitting(true);
    try {
      const res = await axios.post(`${API}/widget/book`, {
        service_id: selectedService.id,
        date: format(selectedDate, "yyyy-MM-dd"),
        start_time: selectedSlot,
        customer_name: form.name,
        customer_email: form.email,
        customer_phone: form.phone,
        notes: form.notes,
      });
      setBooking(res.data);
      setStep(3);
    } catch (err) {
      alert(err.response?.data?.detail || "Booking failed. Please try again.");
    } finally { setSubmitting(false); }
  };

  const pc = settings?.widget_config?.primary_color || "#6366f1";

  return (
    <div className="min-h-screen bg-[#020617] flex items-center justify-center p-4" data-testid="booking-widget">
      <div className="w-full max-w-md">
        {/* Header */}
        <div className="text-center mb-6">
          <div className="w-12 h-12 rounded-xl mx-auto mb-3 flex items-center justify-center" style={{ backgroundColor: `${pc}20`, border: `1px solid ${pc}40` }}>
            <CalendarDays className="w-6 h-6" style={{ color: pc }} />
          </div>
          <h1 className="text-xl font-bold text-white font-heading">{settings?.business_name || "Book Appointment"}</h1>
          {settings?.business_description && <p className="text-sm text-slate-400 mt-1">{settings.business_description}</p>}
        </div>

        {/* Progress */}
        <div className="flex items-center justify-center gap-2 mb-6">
          {["Service", "Date & Time", "Details"].map((label, i) => (
            <div key={label} className="flex items-center gap-2">
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${step >= i ? "text-white" : "text-slate-500 border border-slate-700"}`}
                style={step >= i ? { backgroundColor: pc } : {}} data-testid={`step-indicator-${i}`}>
                {step > i ? <Check size={14} /> : i + 1}
              </div>
              {i < 2 && <div className={`w-8 h-0.5 ${step > i ? "bg-indigo-500" : "bg-slate-700"}`} />}
            </div>
          ))}
        </div>

        {/* Card */}
        <div className="bg-slate-950/70 backdrop-blur-xl border border-white/10 rounded-xl p-6">

          {/* Step 0: Service Selection */}
          {step === 0 && (
            <div className="space-y-3" data-testid="step-service">
              <h2 className="text-base font-semibold text-white mb-4">Choose a service</h2>
              {services.length === 0 ? (
                <p className="text-sm text-slate-500 text-center py-4">No services available</p>
              ) : (
                services.map((svc) => (
                  <button key={svc.id} onClick={() => { setSelectedService(svc); setStep(1); }}
                    className="w-full text-left p-4 rounded-lg border border-slate-800 hover:border-indigo-500/40 transition-colors bg-slate-900/50 hover:bg-slate-800/50 group"
                    data-testid={`widget-service-${svc.id}`}>
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="text-sm font-medium text-white group-hover:text-indigo-300 transition-colors">{svc.name}</div>
                        {svc.description && <div className="text-xs text-slate-400 mt-0.5">{svc.description}</div>}
                      </div>
                      <div className="text-right shrink-0 ml-4">
                        <div className="text-sm font-mono text-white">${svc.price.toFixed(2)}</div>
                        <div className="text-xs text-slate-500 flex items-center gap-1"><Clock size={10} />{svc.duration}min</div>
                      </div>
                    </div>
                  </button>
                ))
              )}
            </div>
          )}

          {/* Step 1: Date & Time */}
          {step === 1 && (
            <div data-testid="step-datetime">
              <div className="flex items-center gap-2 mb-4">
                <Button variant="ghost" size="icon" className="h-7 w-7 text-slate-400" onClick={() => setStep(0)} data-testid="back-to-service">
                  <ArrowLeft size={16} />
                </Button>
                <h2 className="text-base font-semibold text-white">Pick date & time</h2>
              </div>
              <div className="flex justify-center mb-4">
                <Calendar mode="single" selected={selectedDate} onSelect={setSelectedDate}
                  disabled={(date) => date < new Date(new Date().setHours(0, 0, 0, 0))}
                  className="rounded-lg border border-slate-800 bg-slate-900/50" data-testid="widget-calendar" />
              </div>
              {selectedDate && (
                <div className="mt-4">
                  <p className="text-sm text-slate-400 mb-2">Available times for {format(selectedDate, "MMM d, yyyy")}</p>
                  {loadingSlots ? (
                    <div className="flex justify-center py-4"><Loader2 className="animate-spin text-slate-500" size={20} /></div>
                  ) : slots.length === 0 ? (
                    <p className="text-xs text-slate-500 text-center py-3">No slots available for this date</p>
                  ) : (
                    <div className="grid grid-cols-4 gap-2">
                      {slots.map((s) => (
                        <button key={s.time} disabled={!s.available}
                          onClick={() => setSelectedSlot(s.time)}
                          className={`py-2 px-1 rounded-lg text-xs font-mono transition-all border ${
                            selectedSlot === s.time
                              ? "text-white border-indigo-500 shadow-[0_0_10px_rgba(99,102,241,0.3)]"
                              : s.available
                                ? "text-slate-300 border-slate-700 hover:border-indigo-500/40"
                                : "text-slate-600 border-slate-800 cursor-not-allowed opacity-40"
                          }`}
                          style={selectedSlot === s.time ? { backgroundColor: pc } : {}}
                          data-testid={`slot-${s.time}`}>
                          {s.time}
                        </button>
                      ))}
                    </div>
                  )}
                  {selectedSlot && (
                    <Button onClick={() => setStep(2)} className="w-full mt-4 text-white" style={{ backgroundColor: pc }} data-testid="continue-to-details">
                      Continue <ArrowRight size={14} className="ml-1" />
                    </Button>
                  )}
                </div>
              )}
            </div>
          )}

          {/* Step 2: Customer Details */}
          {step === 2 && (
            <div data-testid="step-details">
              <div className="flex items-center gap-2 mb-4">
                <Button variant="ghost" size="icon" className="h-7 w-7 text-slate-400" onClick={() => setStep(1)} data-testid="back-to-datetime">
                  <ArrowLeft size={16} />
                </Button>
                <h2 className="text-base font-semibold text-white">Your details</h2>
              </div>
              {/* Summary */}
              <div className="bg-slate-800/40 rounded-lg p-3 mb-4 text-sm border border-slate-700/30">
                <div className="flex justify-between text-slate-300">
                  <span>{selectedService?.name}</span>
                  <span className="font-mono">${selectedService?.price.toFixed(2)}</span>
                </div>
                <div className="text-xs text-slate-500 mt-1">
                  {selectedDate && format(selectedDate, "EEEE, MMM d, yyyy")} at {selectedSlot} · {selectedService?.duration}min
                </div>
              </div>
              <div className="space-y-3">
                <div className="space-y-1.5">
                  <Label className="text-slate-300 text-sm">Name *</Label>
                  <Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
                    placeholder="Your full name" className="bg-slate-900/50 border-slate-700" data-testid="widget-name-input" />
                </div>
                <div className="space-y-1.5">
                  <Label className="text-slate-300 text-sm">Email *</Label>
                  <Input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })}
                    placeholder="your@email.com" className="bg-slate-900/50 border-slate-700" data-testid="widget-email-input" />
                </div>
                <div className="space-y-1.5">
                  <Label className="text-slate-300 text-sm">Phone</Label>
                  <Input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })}
                    placeholder="Phone number" className="bg-slate-900/50 border-slate-700" data-testid="widget-phone-input" />
                </div>
                <Button onClick={handleBook} disabled={submitting || !form.name || !form.email}
                  className="w-full mt-2 text-white" style={{ backgroundColor: pc }} data-testid="confirm-booking-button">
                  {submitting ? <Loader2 className="animate-spin mr-2" size={16} /> : null}
                  {submitting ? "Booking..." : "Confirm Booking"}
                </Button>
              </div>
            </div>
          )}

          {/* Step 3: Success */}
          {step === 3 && booking && (
            <div className="text-center py-4" data-testid="booking-success">
              <div className="w-14 h-14 rounded-full mx-auto mb-4 flex items-center justify-center" style={{ backgroundColor: `${pc}20` }}>
                <Check size={28} style={{ color: pc }} />
              </div>
              <h2 className="text-lg font-bold text-white mb-1">Booking Confirmed!</h2>
              <p className="text-sm text-slate-400 mb-4">Your appointment has been scheduled</p>
              <div className="bg-slate-800/40 rounded-lg p-4 text-left text-sm border border-slate-700/30">
                <div className="space-y-2">
                  <div className="flex justify-between"><span className="text-slate-400">Service</span><span className="text-white">{booking.service_name}</span></div>
                  <div className="flex justify-between"><span className="text-slate-400">Date</span><span className="text-white">{booking.date}</span></div>
                  <div className="flex justify-between"><span className="text-slate-400">Time</span><span className="text-white font-mono">{booking.start_time} - {booking.end_time}</span></div>
                </div>
              </div>
              <Button variant="outline" className="mt-4 border-slate-700 text-slate-300"
                onClick={() => { setStep(0); setSelectedService(null); setSelectedDate(null); setSelectedSlot(null); setForm({ name: "", email: "", phone: "", notes: "" }); setBooking(null); }}
                data-testid="book-another-button">
                Book another appointment
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
