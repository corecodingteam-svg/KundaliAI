//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class SignificatorOut {
  /// Returns a new [SignificatorOut] instance.
  SignificatorOut({
    required this.planet,
    required this.planetName,
    required this.score,
    required this.strength,
    this.roles = const [],
  });

  String planet;

  String planetName;

  /// Minimum value: 0.0
  /// Maximum value: 1.0
  num score;

  /// Minimum value: 0.0
  /// Maximum value: 1.0
  num strength;

  List<RoleOut> roles;

  @override
  bool operator ==(Object other) => identical(this, other) || other is SignificatorOut &&
    other.planet == planet &&
    other.planetName == planetName &&
    other.score == score &&
    other.strength == strength &&
    _deepEquality.equals(other.roles, roles);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (planet.hashCode) +
    (planetName.hashCode) +
    (score.hashCode) +
    (strength.hashCode) +
    (roles.hashCode);

  @override
  String toString() => 'SignificatorOut[planet=$planet, planetName=$planetName, score=$score, strength=$strength, roles=$roles]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'planet'] = this.planet;
      json[r'planet_name'] = this.planetName;
      json[r'score'] = this.score;
      json[r'strength'] = this.strength;
      json[r'roles'] = this.roles;
    return json;
  }

  /// Returns a new [SignificatorOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static SignificatorOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "SignificatorOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "SignificatorOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return SignificatorOut(
        planet: mapValueOfType<String>(json, r'planet')!,
        planetName: mapValueOfType<String>(json, r'planet_name')!,
        score: num.parse('${json[r'score']}'),
        strength: num.parse('${json[r'strength']}'),
        roles: RoleOut.listFromJson(json[r'roles']),
      );
    }
    return null;
  }

  static List<SignificatorOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SignificatorOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SignificatorOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, SignificatorOut> mapFromJson(dynamic json) {
    final map = <String, SignificatorOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = SignificatorOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of SignificatorOut-objects as value to a dart map
  static Map<String, List<SignificatorOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<SignificatorOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = SignificatorOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'planet',
    'planet_name',
    'score',
    'strength',
    'roles',
  };
}

