//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class StoredQuestion {
  /// Returns a new [StoredQuestion] instance.
  StoredQuestion({
    required this.questionId,
    required this.createdAt,
    required this.answer,
  });

  String questionId;

  DateTime createdAt;

  Answer answer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is StoredQuestion &&
    other.questionId == questionId &&
    other.createdAt == createdAt &&
    other.answer == answer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (questionId.hashCode) +
    (createdAt.hashCode) +
    (answer.hashCode);

  @override
  String toString() => 'StoredQuestion[questionId=$questionId, createdAt=$createdAt, answer=$answer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'question_id'] = this.questionId;
      json[r'created_at'] = this.createdAt.toUtc().toIso8601String();
      json[r'answer'] = this.answer;
    return json;
  }

  /// Returns a new [StoredQuestion] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static StoredQuestion? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "StoredQuestion[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "StoredQuestion[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return StoredQuestion(
        questionId: mapValueOfType<String>(json, r'question_id')!,
        createdAt: mapDateTime(json, r'created_at', r'')!,
        answer: Answer.fromJson(json[r'answer'])!,
      );
    }
    return null;
  }

  static List<StoredQuestion> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <StoredQuestion>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = StoredQuestion.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, StoredQuestion> mapFromJson(dynamic json) {
    final map = <String, StoredQuestion>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = StoredQuestion.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of StoredQuestion-objects as value to a dart map
  static Map<String, List<StoredQuestion>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<StoredQuestion>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = StoredQuestion.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'question_id',
    'created_at',
    'answer',
  };
}

