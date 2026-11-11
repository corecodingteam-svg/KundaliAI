//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ModelSource {
  /// Returns a new [ModelSource] instance.
  ModelSource({
    required this.text,
    required this.chapter,
    this.verse,
    this.verified = false,
    this.note = '',
  });

  String text;

  String chapter;

  String? verse;

  bool verified;

  String note;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ModelSource &&
    other.text == text &&
    other.chapter == chapter &&
    other.verse == verse &&
    other.verified == verified &&
    other.note == note;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (text.hashCode) +
    (chapter.hashCode) +
    (verse == null ? 0 : verse!.hashCode) +
    (verified.hashCode) +
    (note.hashCode);

  @override
  String toString() => 'ModelSource[text=$text, chapter=$chapter, verse=$verse, verified=$verified, note=$note]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'text'] = this.text;
      json[r'chapter'] = this.chapter;
    if (this.verse != null) {
      json[r'verse'] = this.verse;
    } else {
      json[r'verse'] = null;
    }
      json[r'verified'] = this.verified;
      json[r'note'] = this.note;
    return json;
  }

  /// Returns a new [ModelSource] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ModelSource? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ModelSource[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ModelSource[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ModelSource(
        text: mapValueOfType<String>(json, r'text')!,
        chapter: mapValueOfType<String>(json, r'chapter')!,
        verse: mapValueOfType<String>(json, r'verse'),
        verified: mapValueOfType<bool>(json, r'verified') ?? false,
        note: mapValueOfType<String>(json, r'note') ?? '',
      );
    }
    return null;
  }

  static List<ModelSource> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ModelSource>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ModelSource.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ModelSource> mapFromJson(dynamic json) {
    final map = <String, ModelSource>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ModelSource.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ModelSource-objects as value to a dart map
  static Map<String, List<ModelSource>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ModelSource>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ModelSource.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'text',
    'chapter',
  };
}

