//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaBlock {
  /// Returns a new [DashaBlock] instance.
  DashaBlock({
    required this.vimshottariCurrent,
    required this.yoginiCurrent,
    this.vimshottariMahadashas = const [],
    this.yoginiMahadashas = const [],
    this.vimshottariTree = const [],
    this.yoginiTree = const [],
    required this.balanceAtBirthYears,
  });

  CurrentDasha vimshottariCurrent;

  CurrentDasha yoginiCurrent;

  List<DashaPeriod> vimshottariMahadashas;

  List<DashaPeriod> yoginiMahadashas;

  /// Maha > Antar > Pratyantar (only with include_dasha_tree)
  List<DashaNode>? vimshottariTree;

  /// Maha > Antar (only with include_dasha_tree)
  List<DashaNode>? yoginiTree;

  /// Years of the first Mahadasha left at birth
  num balanceAtBirthYears;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaBlock &&
    other.vimshottariCurrent == vimshottariCurrent &&
    other.yoginiCurrent == yoginiCurrent &&
    _deepEquality.equals(other.vimshottariMahadashas, vimshottariMahadashas) &&
    _deepEquality.equals(other.yoginiMahadashas, yoginiMahadashas) &&
    _deepEquality.equals(other.vimshottariTree, vimshottariTree) &&
    _deepEquality.equals(other.yoginiTree, yoginiTree) &&
    other.balanceAtBirthYears == balanceAtBirthYears;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (vimshottariCurrent.hashCode) +
    (yoginiCurrent.hashCode) +
    (vimshottariMahadashas.hashCode) +
    (yoginiMahadashas.hashCode) +
    (vimshottariTree == null ? 0 : vimshottariTree!.hashCode) +
    (yoginiTree == null ? 0 : yoginiTree!.hashCode) +
    (balanceAtBirthYears.hashCode);

  @override
  String toString() => 'DashaBlock[vimshottariCurrent=$vimshottariCurrent, yoginiCurrent=$yoginiCurrent, vimshottariMahadashas=$vimshottariMahadashas, yoginiMahadashas=$yoginiMahadashas, vimshottariTree=$vimshottariTree, yoginiTree=$yoginiTree, balanceAtBirthYears=$balanceAtBirthYears]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'vimshottari_current'] = this.vimshottariCurrent;
      json[r'yogini_current'] = this.yoginiCurrent;
      json[r'vimshottari_mahadashas'] = this.vimshottariMahadashas;
      json[r'yogini_mahadashas'] = this.yoginiMahadashas;
    if (this.vimshottariTree != null) {
      json[r'vimshottari_tree'] = this.vimshottariTree;
    } else {
      json[r'vimshottari_tree'] = null;
    }
    if (this.yoginiTree != null) {
      json[r'yogini_tree'] = this.yoginiTree;
    } else {
      json[r'yogini_tree'] = null;
    }
      json[r'balance_at_birth_years'] = this.balanceAtBirthYears;
    return json;
  }

  /// Returns a new [DashaBlock] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaBlock? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaBlock[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaBlock[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaBlock(
        vimshottariCurrent: CurrentDasha.fromJson(json[r'vimshottari_current'])!,
        yoginiCurrent: CurrentDasha.fromJson(json[r'yogini_current'])!,
        vimshottariMahadashas: DashaPeriod.listFromJson(json[r'vimshottari_mahadashas']),
        yoginiMahadashas: DashaPeriod.listFromJson(json[r'yogini_mahadashas']),
        vimshottariTree: DashaNode.listFromJson(json[r'vimshottari_tree']),
        yoginiTree: DashaNode.listFromJson(json[r'yogini_tree']),
        balanceAtBirthYears: num.parse('${json[r'balance_at_birth_years']}'),
      );
    }
    return null;
  }

  static List<DashaBlock> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaBlock>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaBlock.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaBlock> mapFromJson(dynamic json) {
    final map = <String, DashaBlock>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaBlock.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaBlock-objects as value to a dart map
  static Map<String, List<DashaBlock>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaBlock>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaBlock.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'vimshottari_current',
    'yogini_current',
    'vimshottari_mahadashas',
    'balance_at_birth_years',
  };
}

