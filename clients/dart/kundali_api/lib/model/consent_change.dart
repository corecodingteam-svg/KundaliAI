//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ConsentChange {
  /// Returns a new [ConsentChange] instance.
  ConsentChange({
    required this.at,
    required this.action,
    this.details = const {},
  });

  DateTime at;

  String action;

  Map<String, Object> details;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ConsentChange &&
    other.at == at &&
    other.action == action &&
    _deepEquality.equals(other.details, details);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (at.hashCode) +
    (action.hashCode) +
    (details.hashCode);

  @override
  String toString() => 'ConsentChange[at=$at, action=$action, details=$details]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'at'] = this.at.toUtc().toIso8601String();
      json[r'action'] = this.action;
      json[r'details'] = this.details;
    return json;
  }

  /// Returns a new [ConsentChange] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ConsentChange? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ConsentChange[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ConsentChange[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ConsentChange(
        at: mapDateTime(json, r'at', r'')!,
        action: mapValueOfType<String>(json, r'action')!,
        details: mapCastOfType<String, Object>(json, r'details')!,
      );
    }
    return null;
  }

  static List<ConsentChange> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ConsentChange>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ConsentChange.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ConsentChange> mapFromJson(dynamic json) {
    final map = <String, ConsentChange>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ConsentChange.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ConsentChange-objects as value to a dart map
  static Map<String, List<ConsentChange>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ConsentChange>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ConsentChange.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'at',
    'action',
    'details',
  };
}

