/// Native OS Home-Screen Widget snapshot model (Android AppWidget/Glance & iOS WidgetKit).
///
/// When `home_widget` is enabled in `pubspec.yaml`, call `HomeWidget.saveWidgetData`
/// with the keys returned by [toWidgetPayload] and trigger `HomeWidget.updateWidget`.
class HomeWidgetSnapshot {
  const HomeWidgetSnapshot({
    required this.agentName,
    required this.pendingApprovals,
    required this.activeGoals,
    required this.spacesCount,
    required this.onlineNodes,
    required this.briefPreview,
  });

  final String agentName;
  final int pendingApprovals;
  final int activeGoals;
  final int spacesCount;
  final int onlineNodes;
  final String briefPreview;

  factory HomeWidgetSnapshot.fromBootstrap(Map<String, dynamic> data) {
    final status = (data['status'] as Map<String, dynamic>?) ?? {};
    final profile = (data['profile'] as Map<String, dynamic>?) ?? {};
    final pending = (data['pending'] as List?) ?? const [];
    final spaces = (data['spaces'] as List?) ?? const [];
    final stack = ((data['network'] as Map<String, dynamic>?)?['stack'] as List?) ?? const [];
    final online = stack.where((n) => (n as Map)['online'] == true).length;

    return HomeWidgetSnapshot(
      agentName: (profile['agent_name_ar'] ?? profile['agent_name'] ?? 'نبض').toString(),
      pendingApprovals: pending.length,
      activeGoals: (status['goals_active'] as num?)?.toInt() ?? 0,
      spacesCount: spaces.length,
      onlineNodes: online,
      briefPreview: (status['last_brief_text'] ?? '').toString(),
    );
  }

  Map<String, String> toWidgetPayload() => {
        'nabdh_agent_name': agentName,
        'nabdh_pending_approvals': '$pendingApprovals',
        'nabdh_active_goals': '$activeGoals',
        'nabdh_spaces_count': '$spacesCount',
        'nabdh_online_nodes': '$onlineNodes',
        'nabdh_brief_preview': briefPreview.isEmpty
            ? 'All quiet — tap to open Hayula Nabdh'
            : (briefPreview.length > 140 ? '${briefPreview.substring(0, 140)}…' : briefPreview),
      };
}
