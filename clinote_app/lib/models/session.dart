class SessionFlags {
  final bool isUrgent;
  final bool requiresReview;
  final bool followUpNeeded;

  SessionFlags({
    required this.isUrgent,
    required this.requiresReview,
    required this.followUpNeeded,
  });

  factory SessionFlags.fromJson(Map<String, dynamic> json) {
    return SessionFlags(
      isUrgent: json['is_urgent'] as bool? ?? false,
      requiresReview: json['requires_review'] as bool? ?? true,
      followUpNeeded: json['follow_up_needed'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'is_urgent': isUrgent,
      'requires_review': requiresReview,
      'follow_up_needed': followUpNeeded,
    };
  }
}

class Session {
  final String sessionId;
  final String patientId;
  final String state;
  final String sessionType;
  final SessionFlags flags;
  final String createdBy;
  final num? audioDurationS;
  final String? transcriptId;
  final int notesCount;
  final int approvedCount;
  final String createdAt;
  final String updatedAt;

  Session({
    required this.sessionId,
    required this.patientId,
    required this.state,
    required this.sessionType,
    required this.flags,
    required this.createdBy,
    this.audioDurationS,
    this.transcriptId,
    required this.notesCount,
    required this.approvedCount,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Session.fromJson(Map<String, dynamic> json) {
    return Session(
      sessionId: json['session_id'] as String,
      patientId: json['patient_id'] as String,
      state: json['state'] as String,
      sessionType: json['session_type'] as String,
      flags: SessionFlags.fromJson(json['flags'] as Map<String, dynamic>? ?? {}),
      createdBy: json['created_by'] as String,
      audioDurationS: json['audio_duration_s'] as num?,
      transcriptId: json['transcript_id'] as String?,
      notesCount: json['notes_count'] as int? ?? 0,
      approvedCount: json['approved_count'] as int? ?? 0,
      createdAt: json['created_at'] as String? ?? '',
      updatedAt: json['updated_at'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'session_id': sessionId,
      'patient_id': patientId,
      'state': state,
      'session_type': sessionType,
      'flags': flags.toJson(),
      'created_by': createdBy,
      'audio_duration_s': audioDurationS,
      'transcript_id': transcriptId,
      'notes_count': notesCount,
      'approved_count': approvedCount,
      'created_at': createdAt,
      'updated_at': updatedAt,
    };
  }
}
