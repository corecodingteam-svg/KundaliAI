//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ArgsValue {
  /// Returns a new [ArgsValue] instance.
  ArgsValue({
    required this.key,
    this.args = const {},
  });

  String key;

  Map<String, ArgsValue> args;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ArgsValue &&
    other.key == key &&
    _deepEquality.equals(other.args, args);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (key.hashCode) +
    (args.hashCode);

  @override
  String toString() => 'ArgsValue[key=$key, args=$args]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'key'] = this.key;
      json[r'args'] = this.args;
    return json;
  }

  /// Returns a new [ArgsValue] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ArgsValue? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ArgsValue[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ArgsValue[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ArgsValue(
        key: mapValueOfType<String>(json, r'key')!,
        args: ArgsValue.mapFromJson(json[r'args']),
      );
    }
    return null;
  }

  static List<ArgsValue> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ArgsValue>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ArgsValue.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ArgsValue> mapFromJson(dynamic json) {
    final map = <String, ArgsValue>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ArgsValue.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ArgsValue-objects as value to a dart map
  static Map<String, List<ArgsValue>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ArgsValue>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ArgsValue.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'key',
  };
}

