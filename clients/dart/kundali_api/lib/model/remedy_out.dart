//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class RemedyOut {
  /// Returns a new [RemedyOut] instance.
  RemedyOut({
    required this.key,
    required this.kind,
    required this.kindName,
    required this.planet,
    required this.text,
  });

  String key;

  String kind;

  String kindName;

  String planet;

  String text;

  @override
  bool operator ==(Object other) => identical(this, other) || other is RemedyOut &&
    other.key == key &&
    other.kind == kind &&
    other.kindName == kindName &&
    other.planet == planet &&
    other.text == text;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (key.hashCode) +
    (kind.hashCode) +
    (kindName.hashCode) +
    (planet.hashCode) +
    (text.hashCode);

  @override
  String toString() => 'RemedyOut[key=$key, kind=$kind, kindName=$kindName, planet=$planet, text=$text]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'key'] = this.key;
      json[r'kind'] = this.kind;
      json[r'kind_name'] = this.kindName;
      json[r'planet'] = this.planet;
      json[r'text'] = this.text;
    return json;
  }

  /// Returns a new [RemedyOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static RemedyOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "RemedyOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "RemedyOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return RemedyOut(
        key: mapValueOfType<String>(json, r'key')!,
        kind: mapValueOfType<String>(json, r'kind')!,
        kindName: mapValueOfType<String>(json, r'kind_name')!,
        planet: mapValueOfType<String>(json, r'planet')!,
        text: mapValueOfType<String>(json, r'text')!,
      );
    }
    return null;
  }

  static List<RemedyOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <RemedyOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = RemedyOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, RemedyOut> mapFromJson(dynamic json) {
    final map = <String, RemedyOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = RemedyOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of RemedyOut-objects as value to a dart map
  static Map<String, List<RemedyOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<RemedyOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = RemedyOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'key',
    'kind',
    'kind_name',
    'planet',
    'text',
  };
}

