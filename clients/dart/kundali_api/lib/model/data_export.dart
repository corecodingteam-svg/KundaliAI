//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DataExport {
  /// Returns a new [DataExport] instance.
  DataExport({
    required this.generatedAt,
    required this.account,
    this.profiles = const [],
    this.events = const [],
    this.predictions = const [],
    this.feedback = const [],
    this.questions = const [],
    this.reactions = const [],
    this.devices = const [],
    required this.consent,
    this.consentHistory = const [],
  });

  DateTime generatedAt;

  Me account;

  List<Profile> profiles;

  List<LifeEvent> events;

  List<ExportPrediction> predictions;

  List<Feedback> feedback;

  List<StoredQuestion> questions;

  List<ExportReaction> reactions;

  List<Device> devices;

  Consent? consent;

  List<ConsentChange> consentHistory;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DataExport &&
    other.generatedAt == generatedAt &&
    other.account == account &&
    _deepEquality.equals(other.profiles, profiles) &&
    _deepEquality.equals(other.events, events) &&
    _deepEquality.equals(other.predictions, predictions) &&
    _deepEquality.equals(other.feedback, feedback) &&
    _deepEquality.equals(other.questions, questions) &&
    _deepEquality.equals(other.reactions, reactions) &&
    _deepEquality.equals(other.devices, devices) &&
    other.consent == consent &&
    _deepEquality.equals(other.consentHistory, consentHistory);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (generatedAt.hashCode) +
    (account.hashCode) +
    (profiles.hashCode) +
    (events.hashCode) +
    (predictions.hashCode) +
    (feedback.hashCode) +
    (questions.hashCode) +
    (reactions.hashCode) +
    (devices.hashCode) +
    (consent == null ? 0 : consent!.hashCode) +
    (consentHistory.hashCode);

  @override
  String toString() => 'DataExport[generatedAt=$generatedAt, account=$account, profiles=$profiles, events=$events, predictions=$predictions, feedback=$feedback, questions=$questions, reactions=$reactions, devices=$devices, consent=$consent, consentHistory=$consentHistory]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'generated_at'] = this.generatedAt.toUtc().toIso8601String();
      json[r'account'] = this.account;
      json[r'profiles'] = this.profiles;
      json[r'events'] = this.events;
      json[r'predictions'] = this.predictions;
      json[r'feedback'] = this.feedback;
      json[r'questions'] = this.questions;
      json[r'reactions'] = this.reactions;
      json[r'devices'] = this.devices;
    if (this.consent != null) {
      json[r'consent'] = this.consent;
    } else {
      json[r'consent'] = null;
    }
      json[r'consent_history'] = this.consentHistory;
    return json;
  }

  /// Returns a new [DataExport] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DataExport? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DataExport[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DataExport[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DataExport(
        generatedAt: mapDateTime(json, r'generated_at', r'')!,
        account: Me.fromJson(json[r'account'])!,
        profiles: Profile.listFromJson(json[r'profiles']),
        events: LifeEvent.listFromJson(json[r'events']),
        predictions: ExportPrediction.listFromJson(json[r'predictions']),
        feedback: Feedback.listFromJson(json[r'feedback']),
        questions: StoredQuestion.listFromJson(json[r'questions']),
        reactions: ExportReaction.listFromJson(json[r'reactions']),
        devices: Device.listFromJson(json[r'devices']),
        consent: Consent.fromJson(json[r'consent']),
        consentHistory: ConsentChange.listFromJson(json[r'consent_history']),
      );
    }
    return null;
  }

  static List<DataExport> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DataExport>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DataExport.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DataExport> mapFromJson(dynamic json) {
    final map = <String, DataExport>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DataExport.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DataExport-objects as value to a dart map
  static Map<String, List<DataExport>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DataExport>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DataExport.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'generated_at',
    'account',
    'profiles',
    'events',
    'predictions',
    'feedback',
    'questions',
    'reactions',
    'devices',
    'consent',
    'consent_history',
  };
}

