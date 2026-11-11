//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class VargaPlacement {
  /// Returns a new [VargaPlacement] instance.
  VargaPlacement({
    required this.sign,
    required this.house,
    required this.signLord,
  });

  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  /// Minimum value: 1
  /// Maximum value: 12
  int house;

  Planet signLord;

  @override
  bool operator ==(Object other) => identical(this, other) || other is VargaPlacement &&
    other.sign == sign &&
    other.house == house &&
    other.signLord == signLord;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (sign.hashCode) +
    (house.hashCode) +
    (signLord.hashCode);

  @override
  String toString() => 'VargaPlacement[sign=$sign, house=$house, signLord=$signLord]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'sign'] = this.sign;
      json[r'house'] = this.house;
      json[r'sign_lord'] = this.signLord;
    return json;
  }

  /// Returns a new [VargaPlacement] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static VargaPlacement? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "VargaPlacement[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "VargaPlacement[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return VargaPlacement(
        sign: mapValueOfType<int>(json, r'sign')!,
        house: mapValueOfType<int>(json, r'house')!,
        signLord: Planet.fromJson(json[r'sign_lord'])!,
      );
    }
    return null;
  }

  static List<VargaPlacement> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaPlacement>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaPlacement.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, VargaPlacement> mapFromJson(dynamic json) {
    final map = <String, VargaPlacement>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = VargaPlacement.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of VargaPlacement-objects as value to a dart map
  static Map<String, List<VargaPlacement>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<VargaPlacement>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = VargaPlacement.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'sign',
    'house',
    'sign_lord',
  };
}

