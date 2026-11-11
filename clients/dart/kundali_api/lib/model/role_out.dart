//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class RoleOut {
  /// Returns a new [RoleOut] instance.
  RoleOut({
    required this.kind,
    required this.house,
    required this.via,
    required this.text,
  });

  String kind;

  int? house;

  String? via;

  String text;

  @override
  bool operator ==(Object other) => identical(this, other) || other is RoleOut &&
    other.kind == kind &&
    other.house == house &&
    other.via == via &&
    other.text == text;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (house == null ? 0 : house!.hashCode) +
    (via == null ? 0 : via!.hashCode) +
    (text.hashCode);

  @override
  String toString() => 'RoleOut[kind=$kind, house=$house, via=$via, text=$text]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
    if (this.house != null) {
      json[r'house'] = this.house;
    } else {
      json[r'house'] = null;
    }
    if (this.via != null) {
      json[r'via'] = this.via;
    } else {
      json[r'via'] = null;
    }
      json[r'text'] = this.text;
    return json;
  }

  /// Returns a new [RoleOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static RoleOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "RoleOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "RoleOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return RoleOut(
        kind: mapValueOfType<String>(json, r'kind')!,
        house: mapValueOfType<int>(json, r'house'),
        via: mapValueOfType<String>(json, r'via'),
        text: mapValueOfType<String>(json, r'text')!,
      );
    }
    return null;
  }

  static List<RoleOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <RoleOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = RoleOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, RoleOut> mapFromJson(dynamic json) {
    final map = <String, RoleOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = RoleOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of RoleOut-objects as value to a dart map
  static Map<String, List<RoleOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<RoleOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = RoleOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'house',
    'via',
    'text',
  };
}

