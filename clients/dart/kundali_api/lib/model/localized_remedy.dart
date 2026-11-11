//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedRemedy {
  /// Returns a new [LocalizedRemedy] instance.
  LocalizedRemedy({
    required this.key,
    required this.kind,
    required this.linkedTo,
    this.requiresDisclaimer = true,
    required this.text,
    required this.kindName,
    required this.forText,
  });

  String key;

  String kind;

  /// Rule id or 'planet.<key>.<affliction>'
  String linkedTo;

  bool requiresDisclaimer;

  String text;

  String kindName;

  String forText;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedRemedy &&
    other.key == key &&
    other.kind == kind &&
    other.linkedTo == linkedTo &&
    other.requiresDisclaimer == requiresDisclaimer &&
    other.text == text &&
    other.kindName == kindName &&
    other.forText == forText;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (key.hashCode) +
    (kind.hashCode) +
    (linkedTo.hashCode) +
    (requiresDisclaimer.hashCode) +
    (text.hashCode) +
    (kindName.hashCode) +
    (forText.hashCode);

  @override
  String toString() => 'LocalizedRemedy[key=$key, kind=$kind, linkedTo=$linkedTo, requiresDisclaimer=$requiresDisclaimer, text=$text, kindName=$kindName, forText=$forText]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'key'] = this.key;
      json[r'kind'] = this.kind;
      json[r'linked_to'] = this.linkedTo;
      json[r'requires_disclaimer'] = this.requiresDisclaimer;
      json[r'text'] = this.text;
      json[r'kind_name'] = this.kindName;
      json[r'for_text'] = this.forText;
    return json;
  }

  /// Returns a new [LocalizedRemedy] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedRemedy? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedRemedy[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedRemedy[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedRemedy(
        key: mapValueOfType<String>(json, r'key')!,
        kind: mapValueOfType<String>(json, r'kind')!,
        linkedTo: mapValueOfType<String>(json, r'linked_to')!,
        requiresDisclaimer: mapValueOfType<bool>(json, r'requires_disclaimer') ?? true,
        text: mapValueOfType<String>(json, r'text')!,
        kindName: mapValueOfType<String>(json, r'kind_name')!,
        forText: mapValueOfType<String>(json, r'for_text')!,
      );
    }
    return null;
  }

  static List<LocalizedRemedy> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedRemedy>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedRemedy.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedRemedy> mapFromJson(dynamic json) {
    final map = <String, LocalizedRemedy>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedRemedy.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedRemedy-objects as value to a dart map
  static Map<String, List<LocalizedRemedy>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedRemedy>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedRemedy.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'key',
    'kind',
    'linked_to',
    'text',
    'kind_name',
    'for_text',
  };
}

