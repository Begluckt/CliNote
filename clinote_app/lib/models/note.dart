class NoteHistory {
  final int version;
  final String content;
  final String editedAt;
  final String editedBy;

  NoteHistory({
    required this.version,
    required this.content,
    required this.editedAt,
    required this.editedBy,
  });

  factory NoteHistory.fromJson(Map<String, dynamic> json) {
    return NoteHistory(
      version: json['version'] as int,
      content: json['content'] as String,
      editedAt: json['edited_at'] as String,
      editedBy: json['edited_by'] as String,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'version': version,
      'content': content,
      'edited_at': editedAt,
      'edited_by': editedBy,
    };
  }
}

class Note {
  final String noteId;
  final String sessionId;
  final String type;
  final String state;
  final String content;
  final int version;
  final List<NoteHistory> history;
  final String? approvedBy;
  final String? approvedAt;
  final String createdAt;
  final String updatedAt;

  Note({
    required this.noteId,
    required this.sessionId,
    required this.type,
    required this.state,
    required this.content,
    required this.version,
    required this.history,
    this.approvedBy,
    this.approvedAt,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Note.fromJson(Map<String, dynamic> json) {
    var historyList = json['history'] as List? ?? [];
    List<NoteHistory> parsedHistory = historyList.map((i) => NoteHistory.fromJson(i)).toList();

    return Note(
      noteId: json['note_id'] as String,
      sessionId: json['session_id'] as String,
      type: json['type'] as String,
      state: json['state'] as String,
      content: json['content'] as String,
      version: json['version'] as int? ?? 1,
      history: parsedHistory,
      approvedBy: json['approved_by'] as String?,
      approvedAt: json['approved_at'] as String?,
      createdAt: json['created_at'] as String? ?? '',
      updatedAt: json['updated_at'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'note_id': noteId,
      'session_id': sessionId,
      'type': type,
      'state': state,
      'content': content,
      'version': version,
      'history': history.map((e) => e.toJson()).toList(),
      'approved_by': approvedBy,
      'approved_at': approvedAt,
      'created_at': createdAt,
      'updated_at': updatedAt,
    };
  }
}
