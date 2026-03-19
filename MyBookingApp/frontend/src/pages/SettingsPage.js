import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { toast } from "sonner";
import { Save } from "lucide-react";

const DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"];

export default function SettingsPage() {
  const [settings, setSettings] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.get("/settings").then((r) => setSettings(r.data)).catch(() => toast.error("Failed to load settings"));
  }, []);

  const updateField = (field, value) => setSettings((s) => ({ ...s, [field]: value }));
  const updateHours = (day, field, value) => {
    setSettings((s) => ({
      ...s,
      working_hours: { ...s.working_hours, [day]: { ...s.working_hours[day], [field]: value } },
    }));
  };
  const updateWidget = (field, value) => {
    setSettings((s) => ({
      ...s,
      widget_config: { ...s.widget_config, [field]: value },
    }));
  };

  const save = async () => {
    setSaving(true);
    try {
      await api.put("/settings", {
        business_name: settings.business_name,
        business_description: settings.business_description,
        working_hours: settings.working_hours,
        widget_config: settings.widget_config,
      });
      toast.success("Settings saved");
    } catch { toast.error("Failed to save"); }
    finally { setSaving(false); }
  };

  if (!settings) return <div className="text-slate-500 text-center py-12">Loading...</div>;

  return (
    <div data-testid="settings-page" className="space-y-6 animate-fade-in max-w-3xl">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight font-heading text-white">Settings</h1>
        <Button onClick={save} disabled={saving} className="bg-indigo-500 hover:bg-indigo-600" data-testid="save-settings-button">
          <Save size={16} className="mr-1" /> {saving ? "Saving..." : "Save Changes"}
        </Button>
      </div>

      {/* Business Info */}
      <Card className="bg-slate-900/50 border-slate-800">
        <CardHeader className="pb-4">
          <CardTitle className="text-base text-white font-heading">Business Information</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label className="text-slate-300 text-sm">Business Name</Label>
            <Input value={settings.business_name || ""} onChange={(e) => updateField("business_name", e.target.value)}
              className="bg-slate-800 border-slate-700 max-w-md" data-testid="business-name-input" />
          </div>
          <div className="space-y-2">
            <Label className="text-slate-300 text-sm">Description</Label>
            <Input value={settings.business_description || ""} onChange={(e) => updateField("business_description", e.target.value)}
              placeholder="Brief description of your business" className="bg-slate-800 border-slate-700 max-w-md" data-testid="business-description-input" />
          </div>
        </CardContent>
      </Card>

      {/* Working Hours */}
      <Card className="bg-slate-900/50 border-slate-800">
        <CardHeader className="pb-4">
          <CardTitle className="text-base text-white font-heading">Working Hours</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {DAYS.map((day) => {
            const h = settings.working_hours?.[day] || { start: "09:00", end: "17:00", enabled: false };
            return (
              <div key={day} className="flex items-center gap-4" data-testid={`hours-${day}`}>
                <div className="w-24 text-sm text-slate-300 capitalize">{day}</div>
                <Switch checked={h.enabled} onCheckedChange={(v) => updateHours(day, "enabled", v)} data-testid={`hours-toggle-${day}`} />
                <Input type="time" value={h.start} onChange={(e) => updateHours(day, "start", e.target.value)} disabled={!h.enabled}
                  className="w-32 bg-slate-800 border-slate-700 text-sm disabled:opacity-40" data-testid={`hours-start-${day}`} />
                <span className="text-slate-500 text-sm">to</span>
                <Input type="time" value={h.end} onChange={(e) => updateHours(day, "end", e.target.value)} disabled={!h.enabled}
                  className="w-32 bg-slate-800 border-slate-700 text-sm disabled:opacity-40" data-testid={`hours-end-${day}`} />
              </div>
            );
          })}
        </CardContent>
      </Card>

      {/* Widget Config */}
      <Card className="bg-slate-900/50 border-slate-800">
        <CardHeader className="pb-4">
          <CardTitle className="text-base text-white font-heading">Widget Appearance</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center gap-4">
            <div className="space-y-2">
              <Label className="text-slate-300 text-sm">Primary Color</Label>
              <div className="flex items-center gap-2">
                <input type="color" value={settings.widget_config?.primary_color || "#6366f1"}
                  onChange={(e) => updateWidget("primary_color", e.target.value)}
                  className="w-10 h-10 rounded-lg border border-slate-700 cursor-pointer bg-transparent" data-testid="widget-primary-color" />
                <span className="text-xs font-mono text-slate-500">{settings.widget_config?.primary_color || "#6366f1"}</span>
              </div>
            </div>
            <div className="space-y-2">
              <Label className="text-slate-300 text-sm">Accent Color</Label>
              <div className="flex items-center gap-2">
                <input type="color" value={settings.widget_config?.accent_color || "#8b5cf6"}
                  onChange={(e) => updateWidget("accent_color", e.target.value)}
                  className="w-10 h-10 rounded-lg border border-slate-700 cursor-pointer bg-transparent" data-testid="widget-accent-color" />
                <span className="text-xs font-mono text-slate-500">{settings.widget_config?.accent_color || "#8b5cf6"}</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
