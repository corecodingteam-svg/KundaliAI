//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class VargaPlanet {
  /// Returns a new [VargaPlanet] instance.
  VargaPlanet({
    required this.sign,
    required this.house,
    required this.signLord,
    required this.planet,
    this.vargottama,
  });

  /// Minimum value: 1
  /// Maximum value: 12
  int sign;

  /// Minimum value: 1
  /// Maximum value: 12
  int house;

  Planet signLord;

  Planet planet;

  /// Same sign in D1 and D9 (set on the D9 chart only)
  bool? vargottama;

  @override
  bool operator ==(Object other) => identical(this, other) || other is VargaPlanet &&
    other.sign == sign &&
    other.house == house &&
    other.signLord == signLord &&
    other.planet == planet &&
    other.vargottama == vargottama;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (sign.hashCode) +
    (house.hashCode) +
    (signLord.hashCode) +
    (planet.hashCode) +
    (vargottama == null ? 0 : vargottama!.hashCode);

  @override
  String toString() => 'VargaPlanet[sign=$sign, house=$house, signLord=$signLord, planet=$planet, vargottama=$vargottama]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'sign'] = this.sign;
      json[r'house'] = this.house;
      json[r'sign_lord'] = this.signLord;
      json[r'planet'] = this.planet;
    if (this.vargottama != null) {
      json[r'vargottama'] = this.vargottama;
    } else {
      json[r'vargottama'] = null;
    }
    return json;
  }

  /// Returns a new [VargaPlanet] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static VargaPlanet? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "VargaPlanet[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "VargaPlanet[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return VargaPlanet(
        sign: mapValueOfType<int>(json, r'sign')!,
        house: mapValueOfType<int>(json, r'house')!,
        signLord: Planet.fromJson(json[r'sign_lord'])!,
        planet: Planet.fromJson(json[r'planet'])!,
        vargottama: mapValueOfType<bool>(json, r'vargottama'),
      );
    }
    return null;
  }

  static List<VargaPlanet> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaPlanet>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaPlanet.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, VargaPlanet> mapFromJson(dynamic json) {
    final map = <String, VargaPlanet>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = VargaPlanet.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of VargaPlanet-objects as value to a dart map
  static Map<String, List<VargaPlanet>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<VargaPlanet>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = VargaPlanet.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'sign',
    'house',
    'sign_lord',
    'planet',
  };
}

