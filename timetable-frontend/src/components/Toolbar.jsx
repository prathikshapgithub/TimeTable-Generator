function Toolbar() {
  return (
    <div className="flex gap-4 mb-6">
      <button className="px-4 py-2 bg-blue-600 text-white rounded-lg">
        Add Slot
      </button>

      <button className="px-4 py-2 bg-gray-200 rounded-lg">
        Load Sample
      </button>

      <button className="px-4 py-2 bg-red-500 text-white rounded-lg">
        Clear All
      </button>

      <button className="px-4 py-2 bg-green-600 text-white rounded-lg">
        Download
      </button>
    </div>
  );
}

export default Toolbar;
