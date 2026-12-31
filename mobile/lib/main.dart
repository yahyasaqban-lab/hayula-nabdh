import 'package:flutter/material.dart';

import 'services/home_widget_bridge.dart';
import 'services/nabdh_api.dart';

void main() {
  runApp(const HayulaNabdhApp());
}

class HayulaNabdhApp extends StatefulWidget {
  const HayulaNabdhApp({super.key});

  @override
  State<HayulaNabdhApp> createState() => _HayulaNabdhAppState();
}

class _HayulaNabdhAppState extends State<HayulaNabdhApp> {
  bool _arabic = true;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Hayula Nabdh · هيولى نبض',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF111827),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFFF97316),
          secondary: Color(0xFFFACC15),
          error: Color(0xFFEF4444),
          surface: Color(0xFF161F30),
          onPrimary: Color(0xFF111827),
          onSurface: Color(0xFFFAF8F4),
        ),
        useMaterial3: true,
      ),
      builder: (context, child) => Directionality(
        textDirection: _arabic ? TextDirection.rtl : TextDirection.ltr,
        child: child ?? const SizedBox.shrink(),
      ),
      home: NabdhHomeShell(
        arabic: _arabic,
        onToggleLang: () => setState(() => _arabic = !_arabic),
      ),
    );
  }
}

class NabdhHomeShell extends StatefulWidget {
  const NabdhHomeShell({
    super.key,
    required this.arabic,
    required this.onToggleLang,
  });

  final bool arabic;
  final VoidCallback onToggleLang;

  @override
  State<NabdhHomeShell> createState() => _NabdhHomeShellState();
}

class _NabdhHomeShellState extends State<NabdhHomeShell> {
  final NabdhApiClient _api = NabdhApiClient();
  int _tab = 0;
  bool _loading = true;
  String? _error;
  Map<String, dynamic>? _data;
  HomeWidgetSnapshot? _widgetSnapshot;
  final TextEditingController _chatCtrl = TextEditingController();
  final List<Map<String, String>> _messages = [];

  @override
  void initState() {
    super.initState();
    _refresh();
  }

  Future<void> _refresh() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final res = await _api.bootstrap();
      setState(() {
        _data = res;
        _widgetSnapshot = HomeWidgetSnapshot.fromBootstrap(res);
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = '$e';
        _loading = false;
      });
    }
  }

  Future<void> _sendChat() async {
    final text = _chatCtrl.text.trim();
    if (text.isEmpty) return;
    _chatCtrl.clear();
    setState(() => _messages.add({'role': 'user', 'text': text}));
    try {
      final r = await _api.chat(text, lang: widget.arabic ? 'ar' : 'en');
      final choices = r['choices'] as List?;
      final reply = choices != null && choices.isNotEmpty
          ? ((choices.first as Map)['message'] as Map)['content'].toString()
          : (r['error'] ?? '...').toString();
      setState(() => _messages.add({'role': 'agent', 'text': reply}));
      if (r['created_space'] != null || r['created_goal'] != null) {
        _refresh();
      }
    } catch (e) {
      setState(() => _messages.add({'role': 'agent', 'text': 'Error: $e'}));
    }
  }

  void _openPairingDialog() {
    final urlCtrl = TextEditingController(text: _api.baseUrl);
    final keyCtrl = TextEditingController(text: _api.apiKey);
    showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: const Color(0xFF141625),
        title: Text(widget.arabic ? 'ربط خادم هيولى نبض' : 'Pair Nabdh Server'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: urlCtrl,
              decoration: const InputDecoration(
                labelText: 'Server URL (LAN / Termux / Tunnel)',
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: keyCtrl,
              obscureText: true,
              decoration: const InputDecoration(
                labelText: 'API Key (optional in local mode)',
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: Text(widget.arabic ? 'إلغاء' : 'Cancel'),
          ),
          FilledButton(
            onPressed: () {
              _api.baseUrl = urlCtrl.text.trim();
              _api.apiKey = keyCtrl.text.trim();
              Navigator.pop(ctx);
              _refresh();
            },
            child: Text(widget.arabic ? 'اتصال' : 'Connect'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final ar = widget.arabic;
    final pendingCount = ((_data?['pending'] as List?) ?? const []).length;

    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        title: Text(
          ar ? 'هيولى نبض' : 'Hayula Nabdh',
          style: const TextStyle(
            fontWeight: FontWeight.w700,
            color: Color(0xFFFAF8F4),
          ),
        ),
        actions: [
          IconButton(
            onPressed: _openPairingDialog,
            icon: const Icon(Icons.link),
            tooltip: 'Pair Server',
          ),
          TextButton(
            onPressed: widget.onToggleLang,
            child: Text(ar ? 'EN' : 'عربي'),
          ),
          IconButton(
            onPressed: _refresh,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? _buildOfflineCard(ar)
              : IndexedStack(
                  index: _tab,
                  children: [
                    _buildWidgetsTab(ar),
                    _buildChatTab(ar),
                    _buildSpacesTab(ar),
                    _buildApprovalsTab(ar),
                    _buildNetworkTab(ar),
                  ],
                ),
      bottomNavigationBar: NavigationBar(
        backgroundColor: const Color(0xFF11121C),
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: [
          NavigationDestination(
            icon: const Icon(Icons.widgets_outlined),
            label: ar ? 'نبض' : 'Pulse',
          ),
          NavigationDestination(
            icon: const Icon(Icons.chat_bubble_outline),
            label: ar ? 'محادثة' : 'Chat',
          ),
          NavigationDestination(
            icon: const Icon(Icons.auto_awesome_outlined),
            label: ar ? 'مساحات' : 'Spaces',
          ),
          NavigationDestination(
            icon: Badge(
              isLabelVisible: pendingCount > 0,
              label: Text('$pendingCount'),
              child: const Icon(Icons.verified_user_outlined),
            ),
            label: ar ? 'موافقات' : 'Approvals',
          ),
          NavigationDestination(
            icon: const Icon(Icons.hub_outlined),
            label: ar ? 'الشبكة' : 'Network',
          ),
        ],
      ),
    );
  }

  Widget _buildOfflineCard(bool ar) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Card(
          color: const Color(0xFF141625),
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.cloud_off, size: 44, color: Color(0xFFFF5C7A)),
                const SizedBox(height: 12),
                Text(
                  ar
                      ? 'تعذر الاتصال بخادم هيولى نبض'
                      : 'Cannot reach Hayula Nabdh server',
                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                ),
                const SizedBox(height: 6),
                Text(_api.baseUrl, style: const TextStyle(color: Colors.white60)),
                const SizedBox(height: 16),
                Wrap(
                  spacing: 10,
                  children: [
                    FilledButton(
                      onPressed: _openPairingDialog,
                      child: Text(ar ? 'تغيير العنوان' : 'Set Server URL'),
                    ),
                    OutlinedButton(
                      onPressed: _refresh,
                      child: Text(ar ? 'إعادة المحاولة' : 'Retry'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildWidgetsTab(bool ar) {
    final snap = _widgetSnapshot;
    if (snap == null) return const SizedBox.shrink();
    return RefreshIndicator(
      onRefresh: _refresh,
      child: ListView(
        padding: const EdgeInsets.all(14),
        children: [
          Card(
            color: const Color(0xFF141625),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    ar ? 'أهلاً! أنا ${snap.agentName} 🐉' : 'Welcome! I am ${snap.agentName} 🐉',
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      _statTile(ar ? 'موافقات' : 'Approvals', '${snap.pendingApprovals}'),
                      _statTile(ar ? 'أهداف' : 'Goals', '${snap.activeGoals}'),
                      _statTile(ar ? 'مساحات' : 'Spaces', '${snap.spacesCount}'),
                      _statTile(ar ? 'الشبكة' : 'Nodes', '${snap.onlineNodes}'),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 10),
          Card(
            color: const Color(0xFF141625),
            child: ListTile(
              title: Text(ar ? '☀️ الملخص الصباحي' : '☀️ Morning Pulse Brief'),
              subtitle: Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(snap.toWidgetPayload()['nabdh_brief_preview'] ?? ''),
              ),
              trailing: IconButton(
                icon: const Icon(Icons.auto_fix_high, color: Color(0xFFF97316)),
                onPressed: () async {
                  await _api.generateBrief(lang: ar ? 'ar' : 'en');
                  _refresh();
                },
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _statTile(String label, String value) => Column(
        children: [
          Text(
            value,
            style: const TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.w800,
              color: Color(0xFFF97316),
            ),
          ),
          Text(label, style: const TextStyle(fontSize: 12, color: Colors.white60)),
        ],
      );

  Widget _buildChatTab(bool ar) {
    return Column(
      children: [
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.all(14),
            itemCount: _messages.length,
            itemBuilder: (_, i) {
              final m = _messages[i];
              final isUser = m['role'] == 'user';
              return Align(
                alignment: isUser ? AlignmentDirectional.centerEnd : AlignmentDirectional.centerStart,
                child: Container(
                  margin: const EdgeInsets.symmetric(vertical: 4),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: isUser ? const Color(0xFF1C3535) : const Color(0xFF141625),
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: Text(m['text'] ?? ''),
                ),
              );
            },
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(10),
          child: Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _chatCtrl,
                  onSubmitted: (_) => _sendChat(),
                  decoration: InputDecoration(
                    hintText: ar ? 'اسأل نبض أو اكتب: اصنع مساحة...' : 'Ask Nabdh or type: build space: ...',
                    filled: true,
                    fillColor: const Color(0xFF141625),
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              FilledButton(onPressed: _sendChat, child: const Icon(Icons.send)),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildSpacesTab(bool ar) {
    final spaces = (_data?['spaces'] as List?) ?? const [];
    return ListView.builder(
      padding: const EdgeInsets.all(14),
      itemCount: spaces.length,
      itemBuilder: (_, i) {
        final sp = spaces[i] as Map<String, dynamic>;
        final stats = (sp['stats'] as Map<String, dynamic>?) ?? {};
        return Card(
          color: const Color(0xFF141625),
          child: ListTile(
            title: Text((ar ? sp['title_ar'] : sp['title'])?.toString() ?? ''),
            subtitle: Text('${stats['done'] ?? 0}/${stats['total'] ?? 0} · ${sp['kind']}'),
            trailing: Text(
              '${stats['progress'] ?? 0}%',
              style: const TextStyle(color: Color(0xFFF97316), fontWeight: FontWeight.bold),
            ),
          ),
        );
      },
    );
  }

  Widget _buildApprovalsTab(bool ar) {
    final pending = (_data?['pending'] as List?) ?? const [];
    if (pending.isEmpty) {
      return Center(
        child: Text(ar ? 'لا توجد موافقات معلقة 🎉' : 'No pending approvals 🎉'),
      );
    }
    return ListView.builder(
      padding: const EdgeInsets.all(14),
      itemCount: pending.length,
      itemBuilder: (_, i) {
        final a = pending[i] as Map<String, dynamic>;
        final id = a['id'].toString();
        return Card(
          color: const Color(0xFF141625),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('${a['kind']} · $id', style: const TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 6),
                Text(a['description']?.toString() ?? ''),
                const SizedBox(height: 10),
                Row(
                  children: [
                    FilledButton(
                      onPressed: () async {
                        await _api.resolveApproval(id, true);
                        _refresh();
                      },
                      child: Text(ar ? 'موافقة ✓' : 'Approve ✓'),
                    ),
                    const SizedBox(width: 8),
                    OutlinedButton(
                      onPressed: () async {
                        await _api.resolveApproval(id, false);
                        _refresh();
                      },
                      child: Text(ar ? 'رفض ✕' : 'Reject ✕'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildNetworkTab(bool ar) {
    final stack = ((_data?['network'] as Map?)?['stack'] as List?) ?? const [];
    final tickets = ((_data?['tickets'] as Map?)?['tickets'] as List?) ?? const [];
    return ListView(
      padding: const EdgeInsets.all(14),
      children: [
        Text(
          ar ? '🕸️ شبكة Hayula Stack' : '🕸️ Hayula Stack Nodes',
          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
        ),
        const SizedBox(height: 8),
        ...stack.map((raw) {
          final n = raw as Map<String, dynamic>;
          final online = n['online'] == true;
          return Card(
            color: const Color(0xFF141625),
            child: ListTile(
              leading: Icon(
                Icons.circle,
                size: 12,
                color: online ? const Color(0xFFF97316) : const Color(0xFFEF4444),
              ),
              title: Text((ar ? n['name_ar'] : n['name']).toString()),
              subtitle: Text(':${n['port']} · ${n['role']}'),
            ),
          );
        }),
        const SizedBox(height: 14),
        Text(
          ar ? '📋 تذاكر هيولى (:9042)' : '📋 Hayula Tickets (:9042)',
          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
        ),
        const SizedBox(height: 8),
        ...tickets.take(6).map((raw) {
          final t = raw as Map<String, dynamic>;
          return Card(
            color: const Color(0xFF141625),
            child: ListTile(
              title: Text(t['title']?.toString() ?? ''),
              subtitle: Text('${t['author'] ?? t['user']} · ${t['status']}'),
            ),
          );
        }),
      ],
    );
  }
}
