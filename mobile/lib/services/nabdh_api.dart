import 'dart:convert';
import 'dart:io';

/// Lightweight zero-dependency REST client for the Hayula Nabdh Python server.
/// Works over Termux localhost (`http://127.0.0.1:8777`), LAN IP, or Cloudflare Tunnel HTTPS.
class NabdhApiClient {
  NabdhApiClient({
    this.baseUrl = 'http://127.0.0.1:8777',
    this.apiKey = '',
  });

  String baseUrl;
  String apiKey;

  Uri _uri(String path) => Uri.parse('${baseUrl.replaceAll(RegExp(r'/$'), '')}$path');

  Future<Map<String, dynamic>> _request(
    String method,
    String path, {
    Map<String, dynamic>? body,
  }) async {
    final client = HttpClient()..connectionTimeout = const Duration(seconds: 6);
    try {
      final req = await client.openUrl(method, _uri(path));
      req.headers.set(HttpHeaders.acceptHeader, 'application/json');
      if (apiKey.isNotEmpty) {
        req.headers.set('X-API-Key', apiKey);
      }
      if (body != null) {
        req.headers.contentType = ContentType.json;
        req.write(jsonEncode(body));
      }
      final resp = await req.close();
      final text = await resp.transform(utf8.decoder).join();
      final decoded = text.isNotEmpty ? jsonDecode(text) : <String, dynamic>{};
      if (decoded is Map<String, dynamic>) {
        return decoded;
      }
      return {'data': decoded};
    } finally {
      client.close(force: true);
    }
  }

  Future<Map<String, dynamic>> bootstrap() => _request('GET', '/api/bootstrap');

  Future<Map<String, dynamic>> generateBrief({String lang = 'ar'}) =>
      _request('GET', '/api/brief?lang=$lang');

  Future<Map<String, dynamic>> chat(String message, {String lang = 'ar'}) =>
      _request('POST', '/api/chat', body: {'message': message, 'lang': lang});

  Future<Map<String, dynamic>> buildSpace(String prompt) =>
      _request('POST', '/api/spaces/build', body: {'prompt': prompt});

  Future<Map<String, dynamic>> toggleSpaceItem(String slug, String itemId) =>
      _request('POST', '/api/spaces/$slug/toggle', body: {'item_id': itemId});

  Future<Map<String, dynamic>> resolveApproval(String id, bool approve) =>
      _request('POST', '/api/${approve ? 'approve' : 'reject'}/$id');

  Future<Map<String, dynamic>> createGoal(String title, {String cadence = 'once'}) =>
      _request('POST', '/api/goals', body: {'title': title, 'cadence': cadence});

  Future<Map<String, dynamic>> createTicket({
    required String title,
    String desc = '',
    String dept = 'dev',
    String severity = 'info',
  }) =>
      _request('POST', '/api/tickets', body: {
        'title': title,
        'desc': desc,
        'dept': dept,
        'severity': severity,
      });
}
