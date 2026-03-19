import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { Copy, ExternalLink, Code2 } from "lucide-react";

export default function WidgetPreview() {
  const [origin, setOrigin] = useState("");

  useEffect(() => {
    setOrigin(window.location.origin);
  }, []);

  const iframeCode = `<iframe
  src="${origin}/book"
  width="100%"
  height="700"
  frameborder="0"
  style="border: none; border-radius: 12px; max-width: 480px;">
</iframe>`;

  const scriptCode = `<div id="probook-widget"></div>
<script>
(function() {
  var iframe = document.createElement('iframe');
  iframe.src = '${origin}/book';
  iframe.style.width = '100%';
  iframe.style.maxWidth = '480px';
  iframe.style.height = '700px';
  iframe.style.border = 'none';
  iframe.style.borderRadius = '12px';
  document.getElementById('probook-widget').appendChild(iframe);
})();
</script>`;

  const copy = (text) => {
    navigator.clipboard.writeText(text);
    toast.success("Copied to clipboard");
  };

  return (
    <div data-testid="widget-preview-page" className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight font-heading text-white">Booking Widget</h1>
        <Button variant="outline" className="border-slate-700 text-slate-300" onClick={() => window.open("/book", "_blank")} data-testid="open-widget-button">
          <ExternalLink size={14} className="mr-2" /> Open Widget
        </Button>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Embed Code */}
        <div className="space-y-4">
          <Card className="bg-slate-900/50 border-slate-800">
            <CardHeader className="pb-3">
              <CardTitle className="text-base text-white font-heading flex items-center gap-2">
                <Code2 size={16} className="text-indigo-400" /> Embed Code
              </CardTitle>
            </CardHeader>
            <CardContent>
              <Tabs defaultValue="iframe">
                <TabsList className="bg-slate-800 border-slate-700">
                  <TabsTrigger value="iframe" className="text-xs data-[state=active]:bg-slate-700">iframe</TabsTrigger>
                  <TabsTrigger value="script" className="text-xs data-[state=active]:bg-slate-700">Script</TabsTrigger>
                </TabsList>
                <TabsContent value="iframe" className="mt-3">
                  <div className="relative">
                    <pre className="bg-slate-950 border border-slate-800 rounded-lg p-4 text-xs text-slate-300 overflow-x-auto font-mono whitespace-pre-wrap" data-testid="iframe-code">
                      {iframeCode}
                    </pre>
                    <Button variant="ghost" size="icon" className="absolute top-2 right-2 h-7 w-7 text-slate-400 hover:text-white" onClick={() => copy(iframeCode)} data-testid="copy-iframe-code">
                      <Copy size={14} />
                    </Button>
                  </div>
                </TabsContent>
                <TabsContent value="script" className="mt-3">
                  <div className="relative">
                    <pre className="bg-slate-950 border border-slate-800 rounded-lg p-4 text-xs text-slate-300 overflow-x-auto font-mono whitespace-pre-wrap" data-testid="script-code">
                      {scriptCode}
                    </pre>
                    <Button variant="ghost" size="icon" className="absolute top-2 right-2 h-7 w-7 text-slate-400 hover:text-white" onClick={() => copy(scriptCode)} data-testid="copy-script-code">
                      <Copy size={14} />
                    </Button>
                  </div>
                </TabsContent>
              </Tabs>
              <p className="text-xs text-slate-500 mt-3">
                Copy and paste this code into your website to embed the booking widget. It works on any website that supports HTML.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Preview */}
        <Card className="bg-slate-900/50 border-slate-800">
          <CardHeader className="pb-3">
            <CardTitle className="text-base text-white font-heading">Live Preview</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="bg-slate-950 rounded-lg border border-slate-800 overflow-hidden" style={{ height: 600 }}>
              <iframe src="/book" title="Booking Widget Preview" className="w-full h-full border-0" data-testid="widget-preview-iframe" />
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
